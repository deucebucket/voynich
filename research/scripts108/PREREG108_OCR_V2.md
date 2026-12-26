> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 108 preregistration: OCR v2, a second Voynich line recognizer with ablations

Written 2026-11-22, before any v2 model was trained or any v2 crop was scored. Looked at before writing: round 46's report and code, the stroketrace line<->ZL map v1 (counts of mapped/ok lines per split, below), a speed benchmark of two network sizes on 160 cached round-46 inputs (random targets, no error rate), and the font v3 README. No test-page reading by any new model has been made. Deviations go in a dated "Deviations" section of the report, never silently.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Question

Round 46's recognizer (v1, `scripts46/crnn46.py`) reads 18 held-out pages at CER 0.183 [0.132, 0.255] against ZL. Its report names the limits: two test pages carry labels of the neighbouring line, line crops clip words at both ends, training used 63 pages, rare glyphs are never read. Does a v2 that fixes these read the same held-out lines better, which change buys how much, and what still limits it? This is a reading of glyph shapes only. No glyph, word or line is given a meaning.

## Frozen test set and metrics (unchanged from round 46)

- **Test pages:** round 46's 18 test pages (`results46/splits46.json`): f10v f112v f11r f13r f21v f30r f35r f37r f40r f44v f46r f47v f50r f51v f57r f79r f7v f93v. **Test lines:** the same 257 ZL line ids with the same ZL3b and RF1b labels (`results46/lines46.json`, `?` lines dropped). No line of these pages is used for training, validation, synthetic text, the language model or any tuning.
- **Validation pages:** round 46's 9 validation pages (f19r f22v f31r f34r f3v f47r f54r f6r f96r). They pick epochs, the language-model weight, the best configuration and the per-scribe heads. Nothing is chosen on test numbers.
- **Metrics:** CER = Levenshtein edits / reference units, pooled over lines; with spaces and glyph-only; vs ZL3b and vs RF1b (raw and folded `@152`->d, `@222`->y), all with `common46` code. Word accuracy (descriptive). 95% CIs from 2,000 page-block bootstrap resamples of the 18 test pages.
- **v1 vs v2:** paired page bootstrap (same resampled pages for both models) of the difference CER(v1) - CER(v2), 2,000 resamples, 95% CI.

### What each model reads for a test line

A test line is a ZL line id. The image region read for it:

- **v1 as published:** round 46's crop (round-17 mapping). This reproduces 0.183.
- **v1 on corrected lines:** round 46's crop rule applied at the row that the line map v1 assigns to that ZL line (isolates the mapping fix without retraining).
- **v2:** the v2 crop (below) at the row the line map assigns.
- The 3 test lines that are not in the map (f112v.22, f35r.2, f79r.4) use the round-17 row for every model.

The map (data96v2/line_zl/line_zl_map.v1.json, commit 390ac553 on `tool/stroketrace-v2`, confirmed by the stroketrace agent as the file to use) was built with v1's CRNN as a signature against ZL lines n-1, n, n+1 of every page, test pages included. It locates rows; it trains nothing. This is a limit: on test pages the row choice used ZL text and v1's reading. No model is scored against the map's own `cer` fields.

## Data

- **Line map:** line map v1, 171 pages; a line is used for training/validation only when `status == "ok"` and its ZL text has no `?`. Counts (looked at): ok lines on new pages 1,997, on round-46 train pages 806, validation pages 93, test pages 246.
- **Training pool (v2):** all ok lines on every mapped page that is not a test or validation page (2,803 lines; by ZL hand: hand 1 937, hand 2 796, hand 3 941, hand 5 81, hand 4 4, unassigned 44), across all hands and sections.
- **Darkness frames:** round 17's cached deskewed darkness maps for 147 pages; for the other 24 mapped pages the frame is regenerated with `scripts17/gallows17/pagegeom.build_darkness(page, image, theta, cache=False)` at the map's theta, checking that the returned ty equals the map's ty (page dropped and listed if not). Written to `var/round108/`, never to `results17/cache`.
- **Hands and quires:** from the ZL3b page headers (`$H`, `$Q`).

## v2 components (each ablated)

1. **LINE (line data).** Crop at the map row with ink-derived geometry: start at columns x0-1.0p .. x1+1.0p; extend each side while text-band ink (rows cy-0.6p .. cy+0.3p) continues with gaps under 0.8p, up to 3p extra; fit the text centre line through the column segments (about 6p wide; row of the smoothed ink peak within cy +- 0.5p; Theil-Sen, slope capped at 0.05) and straighten the band along it; band rows centre-1.0p .. centre+0.55p, 0.3p white padding on both sides; ink rendered as 255 - 1.5 x darkness, scaled to height 64 (as v1). **Ablation (-LINE):** same mapped rows, round 46's crop rule (cy-1.3p..cy+0.6p, x0-0.8p..x1+0.8p, band 0.3p..1.8p, no straightening).
2. **DATA.** Training pool above. **Ablation (-DATA):** only round 46's 63 training pages (their ok lines in the map).
3. **AUG.** Round 46's light augmentation plus, each with probability 0.5: elastic warp (displacement field sigma 4-8 px, amplitude 1-3 px at height 64), stroke-width jitter (grey dilation or erosion, 3x3), fading (contrast x0.4-1.0 and gamma 0.7-1.5), paint-wash overlay (1-3 smooth ellipses of grey 0.05-0.3), slant (shear -0.15..0.15). **Ablation (-AUG):** round 46's augmentation only.
4. **SYN (synthetic pretraining).** 30,000 synthetic lines, then fine-tuning on real lines. Half are rendered with font v3 (`results95/font_v3`, the six families, the family of the source page's hand where it exists, otherwise random) from ZL3b text of lines 3-12 words long taken from pages that are neither test nor validation pages (including pages without a mapped image); half are real-crop collages: words cut from training-pool lines whose ZL word count equals 1 + the number of ink gaps over 0.15p, recombined into new lines of the same hand. Both get the AUG transforms. **Ablation (-SYN):** no pretraining.
5. **MODEL.** A larger CRNN (conv channels 48-96-192-256, 3-layer BiLSTM of 256), CTC with label smoothing 0.1 (loss = 0.9 CTC + 0.1 x mean frame cross-entropy to uniform); output vocabulary: EVA letters, the six bench ligatures, every `@NNN;` / `{c@NNN;h}` code with at least 5 occurrences in the training pool as its own token, the rest as one shared token `@*` (scored as a substitution against the specific ZL code: no credit for `@*`). **Ablation (-MODEL):** v1's network (crnn46, 192 units), no smoothing, every code its own token.
6. **HEADS (per-scribe fine-tuning).** After training, the output layer is copied and fine-tuned per hand (hands with >= 100 training-pool lines), all other weights frozen, 5 epochs, lr 3e-4; at reading time the page's ZL hand selects the head (shared head otherwise). Kept only if validation CER improves.
7. **LM (decoding).** Character 6-gram model with Witten-Bell interpolation over the output vocabulary plus space and line ends, trained on ZL3b text of pages in the FIT quires (D E G N O S T; round 53's split) with test and validation pages removed. CTC prefix beam search, width 16, shallow fusion; LM weight in {0.1, 0.2, 0.3, 0.5} and insertion bonus in {0, 0.5, 1, 2} picked on validation pages. **Every LM number is reported beside the greedy number. An LM trained on ZL pulls readings toward ZL's conventions (spelling, word breaks), so a lower CER vs ZL with the LM is partly agreement with ZL's habits, not better sight; the primary comparison uses greedy decoding.**

**Training rule (all real-line runs):** AdamW lr 1e-3 (5e-4 when starting from the synthetic checkpoint), batch 1, gradient-norm clip 5, validation CER after every epoch, early stopping lag 8, min 10, max 40 epochs; seed 20261122 + run offset; CPU only, 4 threads; resumable, checkpoint every epoch. Synthetic pretraining: one pass over the 30,000 lines (two pretraining checkpoints: one per network size).

**Runs:** FULL (1-5), -LINE, -DATA, -AUG, -SYN, -MODEL (leave one out), each one seed. HEADS and LM are applied on top of the run with the best validation CER.

**Best configuration:** the run (+ heads, +- LM) with the lowest validation CER, greedy and LM picked separately. Its test numbers are the v2 numbers; every other run's test numbers are reported too.

## Controls

- **C1 positive control (Lima prints, as round 46):** same train/val/test columns, v2 network, v2 augmentation and training rule (no synthetic pretraining, no map). **Pass: test CER <= 0.15.** Handwritten Latin control: no labelled handwritten Latin lines are available in the repo (data101 bastarda LJS 174 holds 38 single-letter crops, no line transcription; no Wellcome lines were found). Not run; stated as a limit.
- **N1 training null, 3 seeds:** the FULL pipeline (including the synthetic checkpoint, which contains no real-image label) trained on training-pool images whose labels are shuffled across pages (derangement, every line gets a label from another page), max 20 epochs. **Must fail: each null CER vs ZL >= 0.60 and >= 2x FULL's CER.** Also reported, descriptive: the synthetic checkpoint read without real fine-tuning.
- **N2 evaluation null, 30 seeds:** best v2 outputs scored against the ZL label of a test line on another test page. Mean, sd, z, ratio. Real must be below every seed with z <= -5.
- **Y yardstick:** RF1b vs ZL on the same test lines (round 46: 0.023 folded, 0.017 glyph-only).

## Outcomes and decision rules

1. **O1 controls:** C1 pass; N1 fail as required; N2 z <= -5. If C1 fails, every v2 number is descriptive only.
2. **O2 v1 vs v2 table (primary):** CER vs ZL with spaces, greedy, 257 test lines. **v2 "improves on v1" if the paired 95% CI of CER(v1 as published) - CER(v2 best greedy) lies above 0.** Also reported with CIs: glyph-only, vs RF1b, with LM, without f35r/f57r, v1 on corrected lines, word accuracy, per stratum.
3. **O3 ablations:** test and validation CER of FULL and each leave-one-out run, with the paired CI of CER(run) - CER(FULL) on test. A component "helps" when that CI lies above 0. One seed per run: run-to-run seed spread is not measured; differences under about 0.01 are not interpreted.
4. **O4 clipping fraction:** share of test lines (and of all mapped lines) whose crop cuts ink at either end: ink in the text band (cy-0.6p..cy+0.3p, a column counts as inked when >= 3 pixels exceed the page's Otsu threshold on darkness) in the outermost 0.1p of the crop and in the 1p strip just outside it. For round 46 crops and v2 crops. Plus the model-side measure from round 46: share of edits that are deletion runs of >= 4 units in the first or last fifth of the line.
5. **O5 per-glyph:** recall and error rate per unit class on test lines (v1 and v2), top confusions, rare classes (s m g h c b x and @-codes) listed with counts. Glyph classes with fewer than 20 test occurrences are listed, not interpreted.
6. **O6 rare-glyph classifier (descriptive):** a small CNN trained on font-v3 renderings (six families, AUG transforms) of every traced `@`-code glyph (placeholders excluded); positive control: accuracy on renderings of a held-out family; applied to real `@`-code crops (located by forced CTC alignment of ZL labels on all mapped non-training lines). Top-1 / top-5 accuracy against chance (1 / number of classes).
7. **O7 remaining errors:** the share of best-v2 test edits by type: line-edge deletion runs, o/a, ch/sh, y/o, gallows t/k/p/f, bench, rare glyph, word-break insertion/deletion, other.

## Outputs

- `scripts108/REPORT108_OCR_V2.md`; results in `results108/`.
- **Full-book second-opinion reading:** best v2 (greedy, no LM, so it does not copy ZL's habits) over every mapped row of the book, with per-glyph confidence, as a text layer labelled "Machine reading (round 108 OCR v2), not a transcription". Lines on training pages were seen in training and are flagged as such; only non-training lines are an independent reading.
- **Disagreement queue:** positions where v2 differs from both ZL and RF1b (classes a/b as round 46) on non-training pages, clean context, ranked by v2 confidence, as an Explore task "Check the reading" for the project owner. Candidates are "not certified": each is a model error or a transcription question, and only a look at the image decides.

## Limits known now

- One seed per run; leave-one-out ablations do not measure interactions.
- The line map used v1 and ZL text to place rows on test pages too (see above).
- The model is trained on ZL; closeness to ZL is not independent evidence for ZL.
- Hands 4 and 5 have few training lines (4 and 81); per-scribe heads are fitted only for hands 1-3.
- Placeholder (untraced) font-v3 glyphs cannot feed the synthetic data or the rare-glyph classifier.
- CPU only (the GPU is reachable only through a job scheduler that is not installed): network size and number of runs are set by the CPU budget.
