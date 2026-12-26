# Round 167 Addendum A. Written after the controls run; it does not change the verdict

Merged after `results167/controls_167.json` existed and before `eval` was run. The prereg (`PREREG167_CAPFREE_DISTANCE.md`, PR #609) is not edited. **The preregistered verdict stays the verdict: `INSTRUMENT_BLIND`.**

## 1. What failed

| Gate | Result | Pass? |
|---|---|---|
| G1 PC-OWN-HALF | canonical D_A 0.873; 30/30 splits ≤ 1.5; mean split D_A / min(Bede, Dante) = 0.28 | pass |
| G2 PC-RANK-RECOVERY | mean Spearman: Bede ORDER 0.980, Bede GLYPH 0.973, Dante ORDER 0.960, Dante GLYPH 0.937 | pass |
| G3 PC-LANGUAGE-SEPARATION | 15/15 = 1.00 (block identification accuracy 0.88) | pass |
| G4 NO-SATURATION | 1.98% of M24 cells undefined (old rule: 57.2% capped or undefined) | pass |
| **G5 NC-STABILITY** | **(a) tau, blocks 0–14 vs 15–29 = 0.649 < 0.80**; (b) mean tau over 30 random halvings = 0.833 | **FAIL** |

For comparison, the old capped D gives tau 0.551 (a) and 0.751 (b).

Part (a) compares the first and second halves of each text. For the long texts these are different content (for example different books of a Bible, or different parts of a treatise). The ranking of the 26 corpora by distance to Voynich therefore depends on which part of each text is used. This is not repaired here. Any change to G5 after it has failed would be post hoc, and the verdict would stay `INSTRUMENT_BLIND` anyway.

## 2. A finding about G1, made after the G1 numbers were seen (post hoc)

The 30 "random" splits produced by `R119.build_equal_token_bifolium_split(seed)` are nearly deterministic. Bifolia are assigned greedily in descending order of token count. The seed only breaks exact token-count ties and places the label-only pages. The 30 G1 splits gave identical running-text halves (the same h2 to 4 decimals). Their D_A varies by sd 0.0018, and the old D varies only through the label metrics.

The same builder produced R119's `sd_half` (seeds 11901+500+k). So `sd_half_m` is close to one split's |FIT − EVAL| difference per metric, not a sampling sd. That makes "own-half D ≈ 1" true by construction: every |z| ≈ 1, so D_A ≈ asinh(1) = 0.88. G1 passes formally, but it is uninformative. This also applies to the PC-OWN-HALF controls of rounds 119–165.

Diagnostic, reported only: `scripts167/1672_split_diag.py`. It (i) counts the distinct running-text FIT page sets the builder produces for both seed lists, and (ii) scores 30 genuinely random equal-token page halves (`lib107.page_split`, seeds 167600–167629) with D_A and the old D against the same `sd_half`. It writes `results167/split_diag_167.json`. No gate depends on it.

## 3. What `eval` does under this addendum

Per the prereg, `eval_167.json` carries `verdict = INSTRUMENT_BLIND` and the gates. In addition, under the key `addendum_a_descriptive`, it holds the rescoring numbers that §4 of the prereg specified:
- every panel entry's D_A, the old D and the secondaries;
- the D_A and old-D rankings;
- the five standard controls computed fresh, with the shuffled-Voynich EVAL control over 30 seeds (mean, sd, z, ratio);
- the R165 own-shuffle null;
- the values the four change rules would take.

All of these are labelled **descriptive and not certified**. No change rule is applied as a conclusion, and no K15, C7 or simulator conclusion is changed by this round.

A G5 diagnostic is also added, reported only: the rank displacement of each corpus between blocks 0–14 and 15–29 under D_A.
