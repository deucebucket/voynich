# Round 155 Report — Proposal N: Cross-Folio Repeating Pharmaceutical Label Visual-Similarity Audit

**Preregistration:** `scripts155/PREREG155_PROPOSAL_N_PHARMA_LABEL_VISUALS.md` (locked 2026-11-24, before any similarity number was computed)
**Execution:** prepared by Kimi (preregistration, window locking, evaluation script); the evaluation was executed by Carl on 2026-11-24 after Kimi's session ended, running her script unmodified except for one plotting compatibility fix noted in §6. No meanings are assigned to any label, plant, or glyph.

## Verdict

**NULL_NO_VISUAL_SIMILARITY** — under the preregistered decision rule, repeated pharmaceutical labels do **not** sit beside visually more-alike painted items than different labels do, for these descriptors and this label-anchored window. All three mandatory controls passed before the verdict was read.

## 1. Question and data

Of 250 pharmaceutical labels (`corpus10b`, `lt = label`), exactly 10 words of length ≥ 3 repeat across ≥ 2 different pharma folios: `okol` (4 folios), `otoldy` (3), and `chor`, `dar`, `okaiin`, `otaldy`, `otaly`, `otoky`, `otor`, `otory` (2 each) — 23 label occurrences. One 700×700 px window was locked on each occurrence in the full-resolution Beinecke scans and eye-verified 23/23 before scoring (`results155/windows_155.json`, `results155/windows_contact_sheet.jpg`). Descriptors were computed on paint pixels only (CIELAB colour histogram relative to each page's vellum reference; log-scaled Hu moments of the paint mask), so paragraph ink cannot drive similarity. Pairs: **17 same-label cross-folio pairs** against **205 different-label cross-folio pairs**.

## 2. Mandatory blind controls (3/3 PASS)

| Control | Gate | Result |
|---|---|---|
| PC-JITTER (descriptor recognises an identical item under jitter) | AUC ≥ 0.90 | **0.9407 PASS** (weakest single window 0.5909) |
| PC-PLANT (test has power: planted same-item groups detected) | p < 0.05 in ≥ 80% of 20 repeats | **power 0.85, median p 0.008 PASS** |
| NC-RANDOM-LABELS (test is calibrated) | false-rejection rate ≤ 0.10 over 30 re-partitions | **0.0 PASS** |

## 3. Primary test (10,000 within-folio label permutations, Holm-corrected)

| Descriptor | Observed S | Null mean ± SD | z | p (Holm) |
|---|---:|---:|---:|---:|
| Colour | 0.0085 | 0.0121 ± 0.0311 | −0.115 | 1.0 |
| Shape | 0.1674 | 0.1006 ± 0.3563 | +0.187 | 1.0 |
| Combined | 0.0658 | 0.0564 ± 0.1316 | +0.071 | 1.0 |

No descriptor approaches significance; colour leans slightly negative. Sensitivity test excluding same-leaf recto/verso pairs keeps the same picture (combined z = +0.342, p_holm = 1.0; shape z = +0.412).

Descriptive per-label values (same-label similarity minus mean different-label similarity, z units; single-pair labels are noise by construction): the two groups with real pair counts lean mildly positive, `okol` +0.135 (6 pairs) and `otoldy` +0.081 (3 pairs); the eight single-pair labels scatter from −0.589 (`otoky`) to +0.834 (`otaly`). Nothing here survives the permutation test, and the report does not pretend otherwise.

## 4. What this rules out, narrowly

If pharma labels named the painted item beside them in a way that shows up as colour or outline-shape resemblance at the 700 px window scale, this test had the power to see a large version of that effect (PC-PLANT) and did not see it. The null is a null **for these descriptors and this window**: it does not exclude a finer visual relation (a single repeated detail, a colour used once per item, resemblance at a tighter crop), and label-to-item association here is by proximity, so a window can include a neighbour's drawing.

## 5. Limits (as preregistered)

- N = 23 windows / 17 same-label pairs gives power only for a large effect; 6 of the 17 pairs come from one word (`okol`).
- No independent "known same plant" pharma/pharma positive pair exists, so power was certified with jittered and planted copies only.
- Windows contain the drawn item plus some paragraph text and neighbouring items for every label alike: noise, not bias.

## 6. Execution note

`scripts155/1552_proposal_n_eval.py` was run twice on 2026-11-24. The first run wrote complete `controls_155.json` and `eval_155.json`, then crashed in `make_figures` at the final save: this matplotlib build rejects the `quality=` keyword on JPEG savefig (line 330). The keyword was removed (the only change to the script) and the script rerun end to end. The two runs' outputs are identical in every field except `elapsed_sec` (10.3 vs 10.4 s), confirming the computation is deterministic under seed 155. Figures from the second run: `results155/same_label_pairs_155.jpg`, `results155/proposal_n_pharma_label_visuals_155.png`.

## Files

- `scripts155/PREREG155_PROPOSAL_N_PHARMA_LABEL_VISUALS.md` — locked preregistration
- `scripts155/1551_prepare_windows.py` — window locking
- `scripts155/1552_proposal_n_eval.py` — evaluation (one plotting fix, §6)
- `results155/windows_155.json`, `results155/windows_contact_sheet.jpg` — locked windows
- `results155/controls_155.json` — control gates
- `results155/eval_155.json` — full result record, verdict `NULL_NO_VISUAL_SIMILARITY`
- `results155/same_label_pairs_155.jpg`, `results155/proposal_n_pharma_label_visuals_155.png` — figures
