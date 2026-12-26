> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 46: an independent Voynich line recognizer trained on the page scans

Issue #153. Preregistration: `scripts46/PREREG46_VOYNICH_OCR.md` (PR #229, merged before any model was trained). CPU only. No glyph, word or line is given a meaning.

## Verdict

**The recognizer reads the script. It is not a better reader than the human transcribers.**

Trained from scratch on 852 lines of 63 pages, it reads 18 held-out pages it never saw at:

- **CER 0.183 against ZL** (95% page-bootstrap CI 0.132-0.255).
- **CER 0.189 against RF1b** (glyph-only, folded).

The controls behave as required:

- **Positive control passes.** On the Lima prints the same pipeline reaches CER 0.057 (rule: at most 0.15).
- **Training nulls fail as required.** The three shuffled-label models score CER 0.69-0.77.
- **Evaluation null.** The real model is below all 30 seeds (z = -102).

The model is still about 8 times further from ZL than RF1b is: the two human transliterations differ by only 0.017-0.023 CER on the same lines. So its readings are a second opinion, not a correction.

Three findings come out of it:

1. **The commas behave as ZL says.** At ZL's uncertain word breaks (`,`) the model emits a space 55% of the time, against 91% at certain breaks (`.`). The difference is 0.35, CI 0.24-0.48, so preregistered hypothesis H-sp is supported.
   - The space posterior has median 0.73 at commas against 0.999 at dots.
   - The ink gap is slightly narrower at commas: 0.206 against 0.224 line pitches, p = 0.0006.
2. **The model breaks 47 ZL words into two.** RF1b breaks 8 of them as well. They are on a contact sheet for review (`results46/extra_spaces.png`).
3. **The model found four mis-mapped pages.** On f31r, f35r, f49r and f57r, the round-17 line mapping (reused by rounds 22 and 24) pairs each image line with the ZL line next to it. Without the two affected test pages, CER is 0.142 against ZL. Most of what remains is whole words lost at line starts and ends, where the line crop clips the text. Without those runs of deletions, the CER is 0.094.

The top-50 disagreements with both transcriptions are mostly model errors at the resolution used. A handful are worth a look (see O4).

## The project owner's words (verbatim, issue #153)

> [project hypothesis, see Research Questions in the ledger]

On the question of understanding: no. The model learned the shapes well enough to read unseen pages at 82% of characters, below the human transcribers. A recognizer has no understanding of content, and none is claimed.

## Data, split, model

- **Lines.** 1,241 running-text lines on the 90 pages that round 17 mapped one-to-one to the transcription. 12 lines with `?` were dropped, leaving 1,229.
- **Split.** Whole pages, stratified by hand x section (seed 20261121):
  - train 63 pages / 852 lines;
  - validation 9 / 120;
  - test 18 pages (20%) / 257 lines (h1 herbal 12, h2 herbal 3, h2 biological 1, h5 herbal 1, h3 stars 1).
- **Unit alphabet.** EVA letters; `ch sh cth ckh cph cfh` as single symbols; `qo` as `q` + `o`; `@NNN;` codes as their own symbols. All breaks (`.`, `,`, `<->`) are spaces in training.
- **Model.** `scripts46/crnn46.py`, a 4-block CNN with a 2-layer BiLSTM (192 units) and CTC. Input is a height-64 band of the line image, cy-1.0p .. cy+0.5p. Trained with `scripts46/463c_train_crnn.py`:
  - AdamW, lr 1e-3, batch 1;
  - light augmentation;
  - early stopping on validation character accuracy (lag 10, min 15, max 60 epochs).
  - It runs on CPU through the round-15 kraken venv's torch. This replaces the preregistered kraken VGSL network; see Deviations.

| run | train lines | best val char-acc | best epoch | epochs run |
|---|---|---|---|---|
| ctl (Lima prints) | 873 | 0.948 | 28 | 39 |
| voy | 852 | 0.731 | 14 | 25 |
| null0 / null1 / null2 (shuffled labels) | 852 | 0.296 / 0.266 / 0.272 | 12 / 28 / 8 | 23 / 39 / 19 |

## Controls

| control | rule | result | pass |
|---|---|---|---|
| C1 positive (Lima prints 1584/1585, silver labels, 19 held-out columns, 209 lines) | CER <= 0.15 | **0.057** [0.048, 0.068]; glyph-only 0.050 | yes |
| N1 training null, 3 seeds (labels shuffled across pages) | each CER >= 0.60 and >= 2 x real (0.366) | 0.690 [0.673, 0.704], 0.763 [0.747, 0.775], 0.765 [0.751, 0.775]. Outputs are frequent-glyph strings like `yo y y oy y y ay` | yes |
| N2 evaluation null, 30 seeds (model output vs ZL label of a line on another test page) | real below every seed, z <= -5 | null mean 0.819, sd 0.0062, min 0.801; real 0.183; **z = -102**, ratio 0.22 (glyph-only z = -113) | yes |
| Y yardstick: RF1b vs ZL, same test lines | descriptive | raw 0.036 (glyph 0.033); folded 0.023 (glyph **0.017**) | - |

Note on the control: the Lima labels are machine readings (three pretrained models agreeing within one edit). The control shows that the pipeline learns a known script from about 870 lines. It does not test handwriting.

## CER tables (test pages, 257 lines, pooled, 2,000 page-block bootstrap)

| reference | with spaces | glyph-only |
|---|---|---|
| ZL3b | **0.183** [0.132, 0.255] | 0.183 [0.129, 0.260] |
| RF1b raw | 0.197 [0.145, 0.267] | 0.201 [0.145, 0.276] |
| RF1b folded (@152 -> d, @222 -> y) | 0.186 [0.135, 0.259] | 0.189 [0.133, 0.265] |
| *RF1b vs ZL (yardstick)* | *0.023* | *0.017* |

| word level (descriptive) | word accuracy |
|---|---|
| model vs ZL | 0.575 (WER 0.425) |
| RF1b folded vs ZL | 0.851 |

| per test stratum vs ZL (with spaces) | CER | lines / pages |
|---|---|---|
| h1 herbal | 0.156 | 123 / 12 |
| h2 herbal | 0.152 | 35 / 3 |
| h2 biological | 0.159 | 43 / 1 |
| h3 stars | 0.161 | 45 / 1 |
| h5 herbal (f57r, mis-mapped) | 0.730 | 11 / 1 |

Training pages (every 3rd line, seen in training): CER 0.109. The gap to 0.18 is mostly the two mis-mapped test pages.

**Sensitivity analysis (not preregistered; `results46/sensitivity46.json`):**

- Without f35r and f57r (the mis-mapped test pages): CER vs ZL is 0.142 [0.114, 0.157], vs RF1b folded 0.145, word accuracy 0.629.
- Of the 1,431 edits that remain, 527 are deletions in runs of 4 or more units, piled at line starts and ends. By line fifth the deletions are 276 / 75 / 46 / 139 / 256: whole words cut off by the line crop.
- Without those runs, CER is 0.094.

## Line-mapping errors found by the model (`scripts46/467_line_shift.py`, `results46/line_shift46.json`)

Each page's model readings were scored against ZL lines n-1, n and n+1. On four pages a neighbouring line fits better than the mapped one by more than 0.15 CER:

| page | split | best shift | CER at shift -1 / 0 / +1 |
|---|---|---|---|
| f31r | val | +1 | 0.738 / 0.655 / 0.368 |
| f35r | test | +1 | 0.720 / 0.511 / 0.280 |
| f49r | train | -1 | 0.266 / 0.702 / 0.744 |
| f57r | test | +1 | 0.784 / 0.730 / 0.263 |

Consequences:

- These four pages carried shifted labels in this round's training (f49r) and validation (f31r).
- Rounds 17, 22 and 24 used the same mapping. Their f31r/f35r/f49r/f57r line-level numbers should be rechecked.

## Per-glyph confusion (`results46/confusion46.json`; without the mis-mapped pages in `sensitivity46.json`)

The most frequent substitutions, ZL -> model, all 18 pages: o->a 27, ch->sh 21, y->o 18, a->o 15, sh->ch 14, y->r 12, t->k 11, e->o 9, k->t 8, p->t 8, y->n 8, e->a 8, l->d 7, l->r 7, d->a 7. Deletions (`<sp>` 190, o 101, e 93, y 81, a 74) come mostly from line-edge clipping and the shifted pages; see the sensitivity analysis.

| unit | ZL count | error rate (all) | error rate (no shifted pages) |
|---|---|---|---|
| o / y / e / a | 1327 / 988 / 1000 / 711 | 0.134 / 0.160 / 0.157 / 0.165 | 0.105 / 0.123 / 0.114 / 0.130 |
| ch / sh | 687 / 294 | 0.160 / 0.187 | 0.116 / 0.139 |
| i / n / r / l / d | 700 / 378 / 339 / 498 / 694 | 0.131 / 0.122 / 0.177 / 0.179 / 0.153 | 0.093 / 0.087 / 0.138 / 0.147 / 0.105 |
| k / t / p / f | 499 / 325 / 79 / 22 | 0.112 / 0.163 / 0.342 / 0.455 | 0.074 / 0.111 / 0.297 / 0.429 |
| cth / ckh / cph / cfh | 68 / 55 / 12 / 7 | 0.279 / 0.255 / 0.333 / 0.571 | 0.170 / 0.130 / 0.273 / 0.400 |
| s / m / g / h / c | 126 / 46 / 10 / 15 / 4 | 0.397 / 0.457 / 1.0 / 0.867 / 0.75 | 0.345 / 0.375 / 1.0 / 0.818 / 0.667 |
| word break | 1856 | 0.127 | 0.108 |

**The e/ee runs and the i-strokes are learned.** `results46/runs_gallows46.json` uses the 104 test lines where model and ZL have the same word count. The model writes exactly the ZL run length for:

| ZL run | exact share |
|---|---|
| single e | 0.82 |
| ee | 0.86 |
| eee | 0.73 (n = 15) |
| single i | 0.80 |
| ii | 0.86 |

**Gallows and bench.** The model keeps the gallows family well apart from the rest. Inside the family:

- t <-> k: 11 / 8
- p -> t: 8
- the benches mostly as deletions: cth 9, ckh 4
- ch <-> sh, the plume: 21 / 14, the largest symmetric confusion

Rare glyphs (g, h, c, b, x, @-codes) are almost never read correctly. There are too few training examples (fewer than 60 each).

## O4: disagreements with both transcriptions

A disagreement is a substitution against ZL whose model unit also differs from RF1b (folded) at the same ZL position.

| count | |
|---|---|
| total | 662 |
| class a (ZL = RF1b, model differs) | 635 |
| class b (ZL != RF1b, model a third reading) | 27 |
| clean context (both ZL neighbours matched) | 230 |
| of those, confidence >= 0.9 | 103 |

The sheet `results46/disagreements.png` shows the top 50 of the 186 clean-context candidates on correctly mapped pages, ranked by model confidence. The list is in `results46/disagreements_top50.json`. 44 are class a, 6 class b.

**The agent's look at the 50 crops (not certified).** Most are model errors, or the red box sits a glyph off. CTC peaks are narrow, so box positions are approximate. A few deserve a human eye:

- #1 f79r.31 `ykeey`: the first glyph looks like an o without a tail.
- #12 f47v.5 `shees`, and #38/#39/#44/#46 `ch`/`sh`: the model reads the other member of the ch/sh pair; the plume is faint or absent in the crop.
- #5 f44v.13, #6 f46r.15, #20 f79r.39, #49 f79r.40 (class b): ZL o/a against RF1b `@221` (o/a/y). The model picks the other letter. These are the known o/a ambiguity spots.
- #4 f79r.23 `qotaiin` and #21 f47v.10 `ltchey`: t vs k. The loop count on the gallows is hard to see at this size.

None of these is claimed as a transcription error.

## O5: spaces

`results46/spaces46.json` covers the ZL breaks on the test lines (drawing breaks excluded): 1,638 dots and 146 commas.

| | dot `.` | comma `,` |
|---|---|---|
| model emits a space there | 0.905 | 0.555 |
| space posterior, median (mean) | 0.999 (0.968) | 0.728 (0.565) |
| ink-free gap, median, in line pitches | 0.224 | 0.206 |

- **H-sp is supported.** The emission difference is 0.351, 95% page-bootstrap CI 0.243-0.483. Posterior Mann-Whitney p = 5e-51; gap Mann-Whitney p = 0.0006.
- **Validity check.** The posterior rises with the measured ink gap, as required, but only weakly: Spearman rho = +0.059, p = 0.018, n = 1,583. The posterior carries more than the raw gap width.
- **Extra breaks.** `results46/extra_spaces46.json` and `results46/extra_spaces.png` (for the project owner):
  - The model inserted 62 spaces where ZL has none.
  - 15 of them sit next to an existing ZL break or a line end (doubled breaks).
  - **47 split a ZL word.** RF1b also breaks at 8 of these 47; 7 are on mis-mapped pages.
  - Examples: f46r.3 `ykal` -> `y kal` (RF1b agrees), f79r.28 `lchey` -> `l chey` (RF1b agrees), f93v.2 `oky` -> `ok y`, f79r.6 `sain` -> `s ain`, f79r.2 `olshee` -> `ol shee` (RF1b agrees). This is the word-carving question in image form.

## O6: output

`results46/heldout_transcription.json` holds the model reading of all 257 test lines, each unit with its confidence (max softmax), output frames and pixel span in `var/round46/lines/<page>_<n>.png`.

## Deviations (dated 2026-11-22)

1. **Trainer and network replaced: ketos, then the kraken VGSL network.** This was decided on training and validation behaviour, before the final test scoring.
   - `ketos train` (463_train.py) took 2 h 07 min for one epoch. The machine's load was 30-60 on 16 cores, and the multi-threaded runs spun in OpenMP waits.
   - A lean loop with kraken's own network (`463b_train_loop.py`, normalisation cached, 1 thread) ran at about 6-10 min per epoch. But with batch 8 every run, the positive control included, stayed at 5-9% validation accuracy after 10 epochs. Batch 1 (the ketos default) did not help.
   - Over-fit tests on 8 control lines: ketos itself reached only 6.8% after 320 updates, and kraken's network stayed at about 2.9 nats/char with tight crops as well. A plain-torch CNN+BiLSTM fitted the same lines within about 300 updates.
   - So the model became `crnn46.CRNN`: height-64 tight band instead of kraken's centre-line normalisation at height 96; control lines cropped to their PAGE polygon; batch 1; gradient-norm clip 5 instead of 1.
   - The early-stopping rule (lag 10, min 15, max 60) and every split are unchanged.
   - The 3rd-pool change (Mp2,1) in 463_train.py happened earlier, after a CTC frame-budget check and before any training.
2. **One trial evaluation was run on interim checkpoints** (around epoch 4) to debug `464_evaluate.py`. It computed test-page numbers (CER vs ZL 0.33 at that point). No training setting was changed after it.
   - Two scoring presentation choices were made after seeing that trial sheet and the final numbers: the clean-context filter and the exclusion of mis-mapped pages from the top-50 sheet (O4), and separating doubled breaks from inside-word breaks (O5 extra spaces).
   - The preregistered quantities are reported unfiltered beside them.
3. **Added, not preregistered:** the line-shift check (467), the sensitivity table (468), word-level accuracy, the e/i run-length and gallows tables (466), and the extra-spaces sheet (469). All are descriptive.
4. **N1 has 3 seeds,** as declared in the preregistration; the issue asked for 30. N2 has 30.

## Limits

- 90 of about 225 pages; stars and biological have 1 test page each. One training seed for the real model.
- The model is trained on ZL, so closeness to ZL is not independent evidence for ZL. RF1b agrees with ZL far more closely (0.017) than the model does with either.
- Line crops come from the automatic round-17 geometry. They clip line ends (most of the remaining error), include neighbouring ascenders and paint, and on 4 pages are mapped to the wrong ZL line.
- CTC positions are frame peaks, so the crop boxes on the sheets can sit a glyph off.
- The positive control is print with machine labels, not a manuscript with a hand transcription.
- Rare glyphs are not learnable from this data.
- The space-posterior validity check passed only weakly (rho 0.06).

## Files

- Scripts: `scripts46/common46.py`, `460_build_lines.py`, `461_build_control.py`, `462_split.py`, `crnn46.py`, `463c_train_crnn.py` (used), `463_train.py` / `463b_train_loop.py` (abandoned kraken paths, kept for the record), `464_evaluate.py`, `465_sheet.py`, `466_runs_gallows.py`, `467_line_shift.py`, `468_sensitivity.py`, `469_extra_spaces.py`.
- Results: `results46/eval46.json`, `confusion46.json`, `disagreements46.json`, `disagreements_top50.json`, `disagreements.png`, `spaces46.json`, `extra_spaces46.json`, `extra_spaces.png`, `heldout_transcription.json`, `line_shift46.json`, `sensitivity46.json`, `runs_gallows46.json`, `train_*.json`, `lines46.json`, `control_lines46.json`, `splits46.json`.
- Not committed (`var/`): line images `var/round46/lines/`, caches, models `var/round46/models_crnn/`.
