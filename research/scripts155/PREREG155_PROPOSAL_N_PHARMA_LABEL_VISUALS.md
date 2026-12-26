> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 155 Preregistration: Wave-4b Proposal N — Cross-Folio Repeating Pharmaceutical Label Visual-Similarity Audit

**Date:** 2026-11-24 · **Source:** `PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx` (Drive tick 115) · **Scope:** purely physical/colour/shape image statistics against preregistered controls. **No meanings are assigned to any label, plant, or glyph.**

## 1. Question
Out of `250` Pharmaceutical (`corpus10b`, `lt = label`) labels, exactly `10` words of length >= 3 repeat across >= 2 different Pharma folios: `okol` (4 folios), `otoldy` (3), `chor`, `dar`, `okaiin`, `otaldy`, `otaly`, `otoky`, `otor`, `otory` (2 each) = **23 label occurrences**. If a Pharma label names a visible item (plant part, colour, shape, container) then two occurrences of the same label should sit beside visually more-alike painted items than labels with different words do.

## 2. Locked windows (before any similarity number is computed)
`scripts155/1551_prepare_windows.py` locks one **700 x 700 px window centred on each of the 23 label occurrences** in the full-resolution Beinecke JPGs (`results155/windows_155.json`, verification sheet `results155/windows_contact_sheet.jpg`). Label centres were found by matching the ZL label *order* on each panel to the visible label sequence, then confirming by eye that the locked cross sits on the label ink (23/23). No similarity score was seen when choosing windows. Windows therefore contain the label's neighbourhood (the drawn item plus some paragraph text and neighbouring items); this is identical for every label, so it adds noise but not bias.

## 3. Descriptors (computed only on *paint* pixels so paragraph ink cannot drive similarity)
Per window (downscaled to 350 px): vellum reference = median CIELAB of the brightest 40% of non-background pixels; **ink** = `dL < -28`; **paint** = not ink, `L > 30`, `(a,b)` distance from vellum `>= 9` (Round 113 thresholds), 3x3 morphological opening to drop anti-aliased text fringes.
- **Colour:** 12 x 12 histogram of `(a - a_vellum, b - b_vellum)` over `[-30, 60]^2` on paint pixels (page-normalised), similarity = Bhattacharyya coefficient (0 if either window has < 150 paint px).
- **Shape:** 7 log-scaled Hu moments of the paint mask, similarity = -L2 distance.
- **Combined:** mean of the two similarities after z-scoring each over all cross-folio window pairs.

## 4. Test
All cross-folio window pairs (same-folio pairs excluded; same-leaf recto/verso pairs are kept in the primary test and removed in a sensitivity test). Statistic `S` = mean similarity of **same-label** cross-folio pairs minus mean similarity of **different-label** cross-folio pairs. Null: `10,000` **within-folio label permutations** (labels shuffled among windows of the same folio, so page/hand/paint-batch effects are preserved). One-sided `p`, Holm-corrected over {colour, shape, combined}. Reported: `S`, null mean +- SD, `z`, `p_holm`, and the same on the no-same-leaf subset.

## 5. Mandatory controls (all must pass before the Voynich verdict is read)
1. **PC-JITTER (descriptor can recognise an identical item):** each window vs a jittered copy of itself (shift +-60 px, scale 0.9-1.1, rotation +-5 deg, brightness/colour jitter) must out-rank its similarity to all other windows with `AUC >= 0.90` on the combined similarity.
2. **PC-PLANT (test has power):** in 5 of the 10 label groups (seeded, 20 repeats) every non-first member is replaced by a jittered copy of the first member; the combined test must reach `p < 0.05` in `>= 80%` of repeats.
3. **NC-RANDOM-LABELS (test is calibrated):** 30 random re-partitions of the 23 windows into groups of the real sizes (cross-folio pairs only); false-rejection rate (`p_combined < 0.05`, 1,000 perms) must be `<= 0.10`.

## 6. Decision rule
- **SAME_LABEL_ITEMS_VISUALLY_SIMILAR:** any of the three Holm-adjusted `p < 0.05` with `S > 0`, and the no-same-leaf sensitivity keeps `S > 0`.
- **NULL_NO_VISUAL_SIMILARITY:** otherwise. A null is a null *for these descriptors and this label-anchored window*; it does not exclude a finer visual relation.

## 7. Limits (stated in advance)
`N = 23` windows / `17` same-label cross-folio pairs (`6` from `okol`) gives power only for a large effect (see PC-PLANT); label-to-item association is by proximity (windows may include a neighbour's drawing); no independent "known same plant" Pharma/Pharma positive pair exists, so power is certified with jittered/planted copies only.
