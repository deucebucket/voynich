> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 46 preregistration: an independent Voynich line recognizer (OCR) trained on the page scans

Written 2026-11-21, before any model was trained. Looked at before writing: the line set (counts, alphabet frequencies of the ZL labels, crop geometry on three lines), the split sizes below and one 40-line, one-epoch timing run (loss only, no error rate). Deviations go in a dated "Deviations" section of the report, never silently.

## The project owner's words (verbatim, issue #153)

> [project hypothesis, see Research Questions in the ledger]

## Question

Can a line recognizer trained from scratch on the page images, with the ZL transliteration as training text, read held-out pages; how close does it come to ZL and to a second, independent transliteration (RF1b); where does it disagree with both; and does it hesitate more at the word breaks ZL marks as uncertain (`,`) than at the certain ones (`.`)? This is a reading of glyph shapes only. No glyph, word or line is given a meaning.

## Data (fixed now)

- **Lines:** the 1,241 running-text lines of the 90 pages that round 17 mapped one-to-one to the transcription (`results17/measure.json`, page modes `strict` + `grid`; the same set rounds 22 and 24 use). 12 lines whose ZL text holds `?` are dropped (1,229 kept).
- **Images:** `scripts46/460_build_lines.py`. The round-17 full-resolution deskewed darkness map of the page (`results17/cache/dark/<page>.npz`, built from the library scans in `library/manuscripts/voynich/source/`), shown as dark ink on white (255 - 1.5 x darkness), rows cy - 1.3p .. cy + 0.6p, columns x0 - 0.8p .. x1 + 0.8p (p = line pitch). Neighbouring-line ascenders and paint can intrude; nothing is masked.
- **Labels:** ZL3b (`ledger/sources/voynich_nu_transliterations/ZL3b-n.txt`, first reading of `[a:b]`) is the training text. RF1b (`RF1b-e.txt`) is the second reading, used only for scoring. Both are encoded by `common46.encode` into one symbol per written unit: single EVA letters; `ch sh cth ckh cph cfh` as one symbol each; `qo` as `q` + `o`; every `@NNN;` code and `{c@NNN;h}` as its own symbol; `.`, `,` and drawing breaks `<->` all become a space (the kind is kept aside for the space test). `!`, `%`, `'` and comments are dropped.
- **RF1b folding** (for one of its two scores): `@152` -> `d` and `@222` -> `y` (round 35: RF1b's d- and y-variants); `@221` (o/a/y) stays its own symbol.

## Split (fixed now; `scripts46/462_split.py`, seed 20261121)

Whole pages. Each page gets its majority (hand, section) stratum: h1 herbal 66 pages, h2 herbal 16, h2 biological 3, h5 herbal 3, h3 stars 2. Per stratum, test = ceil(17%) of pages (>= 1), validation (early stopping only) = round(10%) of the rest when the stratum has >= 4 pages; train = the rest.
Result: **train 63 pages / 852 lines, validation 9 / 120, test 18 pages (20%) / 257 lines** (test strata: h1 herbal 12, h2 herbal 3, h2 biological 1, h5 herbal 1, h3 stars 1). The test pages are scored once, after training ends.

## Recognizer (fixed now; `scripts46/463_train.py`)

kraken 7.2 (`var/ocr-models/kraken/venv`, the round-15 install), CPU only (`-d cpu`, `CUDA_VISIBLE_DEVICES=""`), trained from scratch, `-f path` (bbox lines, kraken's centre-line normalisation), VGSL `[1,96,0,1 Cr3,13,32 Do0.1,2 Mp2,2 Cr3,13,32 Do0.1,2 Mp2,2 Cr3,9,64 Do0.1,2 Mp2,2 Cr3,9,64 Do0.1,2 S1(1x0)1,3 Lbx200 Do0.1,2 Lbx200 Do0.1,2 Lbx200 Do]` (kraken's default network at input height 96), `--augment`, batch 8, AdamW lr 1e-3, early stopping on validation character accuracy with lag 10, min 15 and max 60 epochs, seed 20261121. The best-validation checkpoint is the model. Resumable from checkpoints. The same settings are used for every run below.

## Controls

- **Positive control (C1).** The same pipeline (crop -> path lines -> same network, same settings, from scratch) on a known Latin-alphabet book: the round-15 Lima prints (Doctrina christiana 1584, Tercero cathecismo 1585), silver lines from `var/ocr-models/work/train/silver/` (lines on which three pretrained recognizers agreed within one edit; round 15 estimated their error against a located reference text at ~0.19 for doctrina, so these labels are machine readings, not a hand transcription; no local manuscript with a hand transcription was found). Line count matched to Voynich: 1,246 lines, 107 columns; split by the same rule with the book as stratum: train 77 columns / 873 lines, validation 11 / 164, test 19 / 209. **Pass: held-out CER against the silver labels <= 0.15.** It is a print, not a manuscript; this is stated as a limit.
- **Training null (N1).** The same network trained on the Voynich train+validation images with labels shuffled across pages (each line gets the ZL label of a line on another page; `null0..null2`, seeds 20262121 + k). The null model never sees a true label. **3 seeds** (compute: each run is a full training run; this is fewer than the 30 the issue asks for, declared here, and N2 below supplies the 30-seed null). Scored on the true test labels. **Must fail: every null CER vs ZL >= 0.60 and >= 2x the real model's CER.**
- **Evaluation null (N2), 30 seeds.** The real model's test outputs scored against the ZL labels of other test lines (random derangement within the test set with the partner on a different page). Reports mean, sd, z = (real - mean)/sd, ratio real/mean.
- **Transcriber yardstick (Y).** RF1b vs ZL on the same test lines (glyph-only, folded and raw): the size of human disagreement, next to which the model's error is read.

## Outcomes and rules (fixed now)

CER = Levenshtein edits / reference symbols, pooled over lines (a ratio of sums). Two forms: **with spaces** and **glyph-only** (spaces removed from both strings). 95% CIs from 2,000 page-block bootstrap resamples of the test pages.

1. **O1 control.** C1 CER (with spaces). Pass/fail as above.
2. **O2 Voynich held-out CER vs ZL** (with spaces, glyph-only) and **vs RF1b** (glyph-only raw, glyph-only folded, with spaces folded); per test stratum (descriptive). **The recognizer "reads the script"** if: C1 passes, N1 fails as required, and CER vs ZL (with spaces) is below every N2 seed with z <= -5. If C1 fails, every Voynich number is reported as descriptive only.
3. **O3 confusion.** Unit-level alignment of model output to ZL on test lines; a confusion matrix (substitutions, insertions, deletions per unit); top 20 confusions with counts and their share of the reference unit.
4. **O4 disagreements.** At each ZL position (alignment model->ZL and RF1b(folded)->ZL), a disagreement is a position where the model's unit differs from ZL and from RF1b. Two classes: (a) ZL = RF1b != model (both transcribers agree, the model does not), (b) ZL != RF1b, model a third reading. Ranked by the model's confidence on its unit; top 50 shown with crops in `results46/disagreements.png`. These are **candidates**, not transcription errors: each is either a model error or a transcription error, and only a look at the image decides. The agent's own look at the 50 is reported as "not certified".
5. **O5 spaces.** At every ZL word break on the test lines, kind dot vs comma (drawing breaks excluded): (i) emission rate: share of breaks where the model's output has a space aligned to it; (ii) space posterior: the maximum softmax probability of the space class over the output frames between the two neighbouring glyphs (both neighbours must be matched by the alignment). **Hypothesis H-sp: the model emits spaces less often at commas than at dots**, judged by the 95% page-bootstrap CI of (rate_dot - rate_comma) excluding 0; the posterior medians are reported beside it. Also reported: model spaces where ZL has none (candidate missed breaks) and their count per 1,000 units. Validity check for the posterior (positive control of the space measure): its Spearman correlation with the ink-free pixel gap between the neighbours (longest run of empty columns in the x-height band) must be positive.
6. **O6 output.** `results46/heldout_transcription.json`: for every test line, the model reading (EVA display form), per-unit confidence (max softmax at the unit's frames) and frame span.

## Limits known now

90 of ~225 pages; most are hand 1 herbal (stars and biological have 1 test page each). Line crops come from an automatic line mapping and can clip a line end or include ascenders of the line below. The model is trained on ZL, so its closeness to ZL is not independent evidence that ZL is right; the RF1b scores and the disagreement sheet are the independent part. Only the first reading of ZL alternatives is used. One training seed for the real model.
