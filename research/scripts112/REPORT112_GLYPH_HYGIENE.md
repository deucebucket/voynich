> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 112: glyph-instance hygiene

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger]

Preregistration: `scripts112/PREREG112_GLYPH_HYGIENE.md`, merged in PR #448 before any instance was classified. This round is geometry only. It makes no reading claim and assigns no meaning.

## Verdict

**The automatic CLEAN flag fails its preregistered target.** Of the instances it calls clean, 46 % are clean single glyphs by two blind passes plus adjudication. The target was ≥ 85 %, with a lower bound ≥ 0.75.
- **Agreement:** the two passes agree well (primary-label kappa 0.71 [0.66, 0.76]), so the validation is interpretable.
- **Per class:** only AMBIGUOUS meets its target. INTRUSION, MERGED, DRAWING, FRAGMENT, SPLIT and DAMAGED all miss.
- **Against the label shuffle:** every class except DAMAGED and AMBIGUOUS beats it clearly (z 3.7 to 8.6). So the rules carry real signal. They are not precise enough to act as a clean-instance filter.
- **Positive controls:**
  - P2 (planted fragments) passes, recall 1.00.
  - P1 (planted intrusions) **fails**, recall 0.13. Ink of another line that lands in this line's x-height band is attributed to this line, so INTRUSION is "not interpretable (instrument)" by the prereg gate.
- **Named regression items:** all five pass, including the project owner's f43v case and the f54r @165 case.

**Consumer rule (fixed in the prereg).** CLEAN failed. So `data112/clean_pool.json` and the `clean` flag go to consumers **with a warning**, and must not be called a clean pool. The flag more than doubles the clean rate (0.46 against a book-wide truly-clean share of about 0.22), but more than half of what it passes is still a mess.

Book-wide by eye (design-weighted estimate from the 360 adjudicated items): about **22 %** of the transcription's glyph slots are a clean single glyph with its own ink. The classifier flags 29.9 %.

## 1. Instances

| | |
|---|---|
| Lines | 3,462 lines on 171 pages: round 108's build of `data96v2/line_zl/line_zl_map.v1.json`; ok and weak lines; `data112/lines108.json` |
| Instances | **131,960**: every ZL unit in round 46's alphabet (benches are one unit) |
| Location | Forced CTC alignment of the ZL label with round 46's CRNN on round 108's corrected-row inputs. Then each word is anchored to its ink span, with a font-width prior and boundaries snapped to the least-ink column (deviations D2, D5). |
| Ink | stroketrace v2 strokes where the v2 book run had finished: 37,459 instances, 83 pages. v1 strokes elsewhere: 94,501 instances, as the prereg allows. Each instance records its `trace`. |
| Ownership | Every stroke gets a line: by x-height-band share; v2 pen-start origin (conf ≥ 0.5) or the attached end for strokes crossing two lines; tracer component for floating ink (D4) |
| Table | `data112/glyph_instances.jsonl.gz` (schema in `data112/README.md`) |

## 2. Book-wide counts (classifier v1, frozen)

The code hash and parameters are in `results112/validation/frozen.json`. The full tables are in `results112/summary.json`.

| Primary label | Instances | Share | Any label (multi-label) |
|---|---|---|---|
| MERGED | 40,975 | 31.1 % | 67,353 (51.0 %) |
| CLEAN | 39,474 | **29.9 %** | |
| AMBIGUOUS | 27,952 | 21.2 % | 27,952 |
| INTRUSION | 14,891 | 11.3 % | 19,905 (15.1 %): 12,048 from the line above, 7,857 from below |
| FRAGMENT | 5,335 | 4.0 % | 10,036 |
| SPLIT | 1,808 | 1.4 % | 5,716 |
| DRAWING | 1,244 | 0.9 % | 4,576 |
| DAMAGED | 281 | 0.2 % | 1,215 |

**Clean share by hand.** Two columns:
- **flagged:** the classifier's `clean` share;
- **by eye:** the design-weighted share judged clean by the blind passes, with n = adjudicated items from that hand.

| Hand | Instances | Clean (flagged) | Clean (by eye, n) | INTRUSION (any) |
|---|---|---|---|---|
| 1 | 33,706 | 36.8 % | 22 % (87) | 14.3 % |
| 2 | 39,677 | 28.3 % | 25 % (97) | 16.7 % |
| 3 | 52,169 | 26.6 % | 23 % (58) | 14.4 % |
| 4 | 151 | 28.5 % | 39 % (19) | 10.6 % |
| 5 | 4,084 | 30.4 % | 12 % (66) | 17.5 % |
| no hand in ZL | 2,173 | 30.7 % | 22 % (33) | 11.6 % |

**Other cuts** (flagged):

| Cut | Clean (flagged) | INTRUSION |
|---|---|---|
| Herbal | 38.5 % | 14.0 % |
| Biological | 22.9 % | 18.7 % (highest) |
| Stars | 26.6 % | 14.3 % |
| Pharmaceutical | 24.1 % | 16.3 % |
| Currier A | 36.1 % | |
| Currier B | 27.5 % | |
| Middle words of a line | | 13.1 % |
| First word of a line | | 15.2 % |
| Last word of a line | | **28.3 %**, with AMBIGUOUS 31 % (line ends run into drawings and margins) |
| v2 strokes | 40.6 % | |
| v1 strokes | 25.7 % | |

The v2 strokes give a cleaner picture, and the precision of CLEAN and MERGED is also higher on v2 pages (below).

**SPLIT clusters.**
- On units: y (692), o (665), ch (611), e (472) and d (451).
- On pairs (two units with one ink glyph, or the reverse): d+y, ch+e, i+n, o+l, q+o and d+a.
- About evenly across hands 1 to 3: 1,783, 1,791 and 1,945.

## 3. Validation (prereg section 3)

**Sample.** 360 instances (seed 112112) drawn after the classifier was frozen, stratified by predicted primary label (CLEAN 80, every other class 40) and, within each class, round-robin over hand × section. Dev pages and regression items were excluded.

**Labelling.**
- Two blind passes, A and B, each split across three independent labelling agents (Sonnet).
- The labellers worked from the pixels only: a context panel with the slot box, and an enlarged window (`results112/validation/GUIDE.md`, sheets `results112/validation/sheets/`). They saw no predicted label.
- 113 items differed on any flag or on the primary label. Two adjudicator agents settled them, seeing A's and B's labels but not the classifier. No item lacks adjudication.
- Raw labels: `results112/validation/raw/`.

**Agreement.**
- Primary-label kappa (8 classes): **0.71 [0.66, 0.76]**. That is ≥ 0.40, so the validation is interpretable.
- Per-class binary kappa:

| Class | Kappa |
|---|---|
| CLEAN | 0.71 |
| INTRUSION | 0.75 |
| MERGED | 0.65 |
| FRAGMENT | 0.62 |
| DRAWING | 0.89 |
| SPLIT | 0.84 |
| DAMAGED | 0.74 |
| AMBIGUOUS | 0.78 |

**Results.** Precision is measured on the items sampled from the class, with a Wilson CI. Recall is Horvitz-Thompson weighted, with a stratified bootstrap CI. N1 is the precision under 30 permutations of the predicted labels.

| Class | n | Precision | Target | Recall | Target | Pass | N1 shuffled (z) |
|---|---|---|---|---|---|---|---|
| CLEAN | 80 | **0.46** [0.36, 0.57] | ≥ 0.85, lower bound ≥ 0.75 | 0.61 [0.50, 0.75] | ≥ 0.50 | **no** | 0.19 (z 6.6) |
| INTRUSION | 40 | 0.38 [0.24, 0.53] | 0.60 | 0.40 [0.25, 0.58] | 0.60 | no (also P1 failed) | 0.13 (z 5.0) |
| MERGED | 40 | 0.40 [0.26, 0.55] | 0.60 | 0.65 [0.52, 0.75] | 0.50 | no | 0.19 (z 3.7) |
| DRAWING | 40 | 0.33 [0.20, 0.48] | 0.60 | 0.20 [0.05, 0.52] | 0.50 | no | 0.06 (z 8.6) |
| FRAGMENT | 40 | 0.65 [0.50, 0.78] | 0.50 | 0.15 [0.10, 0.21] | 0.40 | no (recall) | 0.20 (z 6.5) |
| DAMAGED | 40 | 0.07 [0.03, 0.20] | 0.50 | 0.00 | 0.40 | no | 0.13 (z −1.5) |
| SPLIT | 40 | 0.30 [0.18, 0.45] | 0.40 | 0.48 [0.17, 0.97] | 0.30 | no (precision) | 0.05 (z 7.4) |
| AMBIGUOUS | 40 | 0.88 [0.74, 0.95] not a clean glyph | ≥ 0.50 | | | **yes** | 0.79 (z 1.2) |

**What the misses are** (adjudicated truth, primary label, per predicted class):
- **Items the classifier called CLEAN (80):**
  - 37 clean;
  - 16 merged with a neighbour: the cell edge cuts through touching ink that the tracer split into separate components;
  - 11 faded (DAMAGED);
  - 7 intrusion;
  - 5 fragment;
  - 4 ambiguous.
- **Predicted DAMAGED:** 28 of 40 are AMBIGUOUS by eye. The rule fires on cells where the alignment put the slot on near-empty vellum, so the "own ink" is faint noise. In other words DAMAGED catches alignment failures, not fading.
- **Predicted DRAWING:** 10 INTRUSION and 9 AMBIGUOUS. Line ends against drawings are both at once, and the priority order puts INTRUSION first.

**By trace (CLEAN precision):** v2 0.54 (n 26) and v1 0.43 (n 54). MERGED: v2 0.65 and v1 0.22.

**Exploratory** (after the validation, not preregistered; `results112/validation/exploratory.json`):
- CLEAN precision is 0.53 [0.41, 0.66] where own ink is 0.7 to 1.5 × the unit median, and 0.27 outside that range.
- It is 0.15 on hand 5 (n 13).
- No cut reaches 0.85.

## 4. Controls (prereg section 5; `results112/controls.json`)

| Control | Result | Target | Verdict |
|---|---|---|---|
| P1 planted intrusions (229 placed) | recall **0.13** | ≥ 0.80 | **fail**: INTRUSION "not interpretable (instrument)" |
| P2 planted fragments (300) | recall 1.00 | ≥ 0.80 | pass |
| N1 label shuffle (30 seeds) | see the table above | precision falls to the base rate | as expected for 6 of 8 classes; DAMAGED is at the base rate before shuffling, and AMBIGUOUS's base rate is high (0.79) |
| N2 top lines (171 pages) | INTRUSION-from-above rate 0.000, book rate 0.101 | ratio ≤ 0.5 | pass, but trivially: a page's first mapped line has no mapped line above it whose ink could be named |

**P1, why it fails.**
- 200 of the 229 planted copies landed partly in the target line's x-height band. The ownership rule gives isolated ink in a line's core to that line. All 29 that stayed in the interline zone were caught.
- So the detector finds another line's ink only when it hangs between the lines, or crosses and stays connected to its source line. That is what tails and descenders do.
- It cannot find a detached glyph of another line written into this line's own band. The project owner's f43v case was caught because that ink touches line 9's band.
- The control was not re-tuned after it was seen.

## 5. Named regression items (prereg section 4; `results112/regression.json`)

| Item | Result | Matched instance |
|---|---|---|
| f43v l10, font `f_flatbar` source (the project owner's case) | **pass** | f43v.10.54: INTRUSION from line 9, 0.48 p of line-9 ink |
| f43v l10, `p` [1769, 935, 1806, 985] (font agent) | **pass** | f43v.10.29: AMBIGUOUS + INTRUSION (line 9, 0.90 p) + SPLIT |
| f43v l10, paragraph `t` [835, 935, 845, 994] (font agent) | **pass** | f43v.10.0: INTRUSION from line 9, 1.93 p |
| f43v l10, `y` [1425, 975, 1450, 1013], negative | **pass** | f43v.10.18: CLEAN |
| f54r @165 on line 11 (the row round 17 missed) | **pass** (located on row 11) | f54r.11.27: labelled INTRUSION, from line 10 (0.28 p) and line 12 (0.22 p) |

On the @165 item: its window holds some ink owned by lines 10 and 12, and that ink is reported as such, not tuned away. None of the ink counted as its own comes from those lines.

## 6. Carving spots (`results112/carving_spots.{json,tsv}`)

| Kind | Spots |
|---|---|
| One unit, ink shows two (SPLIT a) | 3,907 |
| Ink gap, no ZL space | 2,835 |
| Two units, ink shows one glyph (SPLIT b) | 1,022 |
| ZL space, ink joined | 915 |

These are candidates, not corrections. SPLIT precision is 0.30, so most unit-level spots will be alignment artefacts. The word-level list (ink gap against ZL space) was not validated.

## 7. Workshop

Pushed by `scripts112/1129_push_workshop.py` to the local server only. The DB was backed up first: `var/workshop.db.bak-20261122-0849-pre-r112`. No binary, UI or config change was made in this round.

- **Explore "Is this one glyph?"** 10 `check` task records (`r112-one-glyph-1..10`), 300 items: 120 AMBIGUOUS, 120 MERGED and 60 lowest-confidence CLEAN.
  - **Live**, and checked through the API.
  - Phone-first through the existing check runner.
  - Options: "Yes, one glyph" / "No" / "It's two" / "Part of the line above" / "Part of the line below" / "None / unclear".
  - No validation-sample or regression instance is in it.
  - **0 answers so far.** `scripts112/1127_learn_taps.py` reads them back from the notes export and refits INTRUSION tau and MERGED min-side on the tapped items once there are ≥ 40. The result is a new versioned params file, and the frozen v1 numbers stay as they are. Its first run found 0 notes (`results112/taps_log.json`).
  - The runner's fixed footnote still says "candidates from a machine reading". The UI was not changed.
- **Groups set `r112-hygiene`.** 8 groups, one per primary class. Up to 120 members each, stratified by hand, with crops. All PUTs returned 200.
- **Glyph highlight layer.** 171 pages PUT to `/api/manuscripts/voynich/glyph-instances/<page>`, in the schema agreed with the workshop UI agent. All returned 200, and the read-back was checked. The UI agent's page highlight layer now uses it.

## 8. Consumers

- **Font v3 (font agent).** `data112/r22_crosswalk.json` maps 27,683 round-22 records. 18,131 match an instance at IoU ≥ 0.3, and 10,609 of those are flagged clean.
  - Because CLEAN failed, the crosswalk is to be used as a **mess filter with a warning**: drop the flagged messes. The "clean" ones are not certified clean.
  - The f43v cases it asked about are all caught.
- **Round 108.** Its training pool is fixed by its own prereg. The table is for a later OCR round, under the same warning.
- **Round 111 (bench marks).** The bench units (ch, sh, cth, ckh, cph, cfh) are in the table with the same warning. MERGED dominates them, since benches touch their neighbours.

## 9. Deviations

All were made before the validation sample was drawn, on dev pages (f54r, f10r, f13r, f20v, f26r, f33r, f39v) plus f103r. f103r was the first page looked at, so it was added to the dev pages and excluded from the sample (D6). The rule *forms* of section 2 changed in D1 to D5. That goes beyond the tuning clause, so they are listed here.

- **D1. Glyph window.** The window for the INTRUSION, DRAWING and paint measures is fitted to the unit's own ink: the top is clamped to cy − 1.0 p (cy − 1.3 p for tall units) .. cy − 0.3 p, and the bottom to cy + 0.25 .. 0.6 p. It is no longer the fixed cy − 1.3 p .. cy + 0.6 p. The fixed window always reached into the core of the line above (median foreign ink 0.7 p on f103r).
- **D2. Ink-anchored cells.** Word boundaries are set at the longest ink-free run within ±0.8 p of each aligned space. CTC centres are mapped affinely onto each word's ink span. The reason: CTC peaks sit early, and 43 % of word-final y had no own ink.
- **D3. Own ink at the point level.** Own ink is every centreline point of this line's strokes inside the cell, not whole strokes. One traced stroke often runs through several glyphs.
- **D4. Core band and ownership.**
  - The core band is the measured x-height band, cy −0.22 .. +0.18 p (prereg −0.45 .. +0.25, which overlapped ascenders).
  - Floating strokes take the line of their tracer component. If the component touches two lines, they take the line whose core stroke is nearest to an end.
  - Crossing strokes take the v2 origin (conf ≥ 0.5), else the line of their attached (non-free) end, else the larger core length.
  - Drawing strokes are those > 3 p or with < 40 % of their points in any line window. The tracer's `cls` is not used: v2 sets it from ok rows only.
  - The tall-FRAGMENT test uses ink above cy − 0.4 p (prereg cy − 0.7 p), because gallows tops have a median of cy − 0.6 p.
- **D5. Width prior.** Boundaries inside a word are the mean of the CTC midpoint and a font v3 advance-width split, snapped to the least-ink column within ±0.15 p.
- **Threshold tuning (inside the clause).**
  - INTRUSION tau 0.35 → 0.15 p, minimum share 0.15 → 0.05.
  - MERGED minimum side 0.15 → 0.05 p, with the smaller side as the metric.
  - AMBIGUOUS posterior 0.2 → 0.5.
  - `results112/params_tuned.json`.
- **D7. Storage.**
  - `data112/pages/` (64 MB, the workshop bodies) is git-ignored and regenerated by `1122_classify.py`, rather than committed.
  - The validation sheets are stored as JPEG (17 MB). The labellers saw the PNG originals, which are kept in `var/round112/sheets_png/`.
- **D8. v1 strokes.** The stroketrace v2 book run was at 83 of 204 pages when the final run started, so 72 % of instances use v1 strokes (allowed by the prereg). A refresh on v2 strokes after the book run finishes would be a versioned v1.1 table, and it is not covered by this validation.

## 10. Limits

1. **Location error is the main failure.** Most false CLEANs are a slot a glyph off, or a cell edge cut through touching ink. The ink-anchored, width-prior alignment helps, but it is not a glyph segmenter.
2. **INTRUSION is blind to ink written into this line's own x-height band** (P1). It only finds ink that hangs between lines, or that stays connected to its source line.
3. **DAMAGED measures empty cells, not fading.** Its precision is 0.07. No hole detection was attempted.
4. **v1 strokes on 72 % of instances.** Precision is higher on v2 pages for CLEAN and MERGED, but n is small.
5. **Labellers were agents working from sheets** about 260 px tall per window. The adjudicators noted that FRAGMENT, DAMAGED and AMBIGUOUS calls are the least certain at that resolution.
6. **No reading claim.** Units are ZL's carving, and the carving list is a set of candidates.

## Reproduce

```
<r108 worktree>/scripts108/pause_b.sh python3 scripts112/1120_align.py     # forced alignment (var/round112/align)
python3 scripts112/1121_metrics.py --force                                  # per-instance metrics (var/round112/metrics)
python3 scripts112/1122_classify.py --params results112/params_tuned.json   # labels, tables, carving, workshop bodies
python3 scripts112/1124_regression.py; python3 scripts112/1123_sample.py    # regression items, freeze + sample (once)
python3 scripts112/1125_controls.py; python3 scripts112/1126_evaluate.py; python3 scripts112/1126b_exploratory.py
python3 scripts112/1128_crosswalk.py --recs <font worktree>/results95/work/recs.pkl
python3 scripts112/1129_push_workshop.py push; python3 scripts112/1127_learn_taps.py
```
