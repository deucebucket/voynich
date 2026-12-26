# Round 172: which slot carries within-line word order? (issue #637, lead T1-6)

- Preregistration: `PREREG172_SLOT_ORDER_HEAD_TO_HEAD.md` (locked before any new Voynich number). Addendum A: `PREREG172_ADDENDUM_A.md` (locked after the controls, before the Voynich head-to-head).
- Scripts: `scripts172/1720_repro_r154_r157a.py`, `1721_reproduce.py`, `1722_head_to_head.py`, `1723_diagnostics.py`, `1724_junction_posthoc.py` (post-hoc, descriptive).
- Results: `results172/repro_144_159.json`, `repro154*/`, `repro157a/`, `controls_172.json` (prereg rule), `controls_172a.json` and `eval_172a.json` (Addendum A rule), `diag_172.json`, `junction_172.json`.
- No meanings. "Slot" means a positional substring of an EVA unit sequence.

## Verdict

- **Preregistered rule: `INSTRUMENT_FAIL`.** The prefix plant was named in only 9/30 seeds (gate 27/30), so no Voynich verdict is quoted under that rule.
- **Addendum A: `OUTER(pre)` at lag 1, `BALANCED` at lag 2.** Same statistic and data, repaired verdict rule; all gates pass.
  - Per bit of slot entropy, the two outer slots carry about twice the within-line order signal of the core. This holds pooled and in every hand.
  - The prefix leads the suffix only narrowly. The lead holds in Hands 2 and 3, not in Hand 1, and becomes a tie at 21 classes per slot.
- **Answer to the issue: outer.** Not the middle, and not all three equally.
  - Round 159's direction is confirmed.
  - Round 144's "equal weights" are not a word-order measurement.
  - Round 154/157a's "not outer" does not reproduce from its own script.
- **Post-hoc (not certified):** most of the outer excess comes from one cell, the end of one word against the start of the next (suffix_i to prefix_i+1). With that cell removed, the three slots are roughly level.

## 1. Reproductions with each round's own script

| Round | Number | Published | Rerun here | Match |
|---|---|---|---|---|
| 159 A3 | pre / core / suf lag-1 MI (z) | 0.0643 (+50.5) / 0.0241 (+16.4) / 0.0586 (+21.1) | identical | yes |
| 144 Arm 2 | atomic init / med / fin gain | +0.1507 / +0.1418 / +0.1443 | identical (also raw, Currier A, Currier B) | yes |
| 154 | slot_balance M4b, M4c | 0.680, 0.427 | 0.640, 0.864 (run 1); 0.442, 0.735 (PYTHONHASHSEED=0); 0.660, 0.577 (=1) | **no** |
| 154 | D of M4c | 5.068 | 4.871, 4.388, 4.801 | no |
| 157a | slot_balance M5a / M5b / M5c (8-eval means) | 0.690 / 0.600 / 0.624 | 0.789 / 0.715 / 0.697 | **no** |
| 157a | D of M5a / M5b / M5c; verdict | 4.950 / 4.684 / 4.059; NULL_NO_IMPROVEMENT | 4.860 / 4.116 / 4.250; PARTIAL_IMPROVEMENT | no |

Rounds 154 and 157a cannot be reproduced, and the cause is in the code.
- `_balanced_facet_keys` (`scripts154/1541_m4_lexicalized_barcode.py` lines 288-294) builds its facets from Python's `hash(str) % 2`.
- Python salts string hashes differently in every process, so every run builds a different simulator. Round 157 imports the same function.
- Round 154 based its conclusion on M4b falling to M4c (0.680 to 0.427). In three reruns that step came out 0.640 to 0.864, 0.442 to 0.735 and 0.660 to 0.577: the direction flips in two of three.
- The 157a rerun also changes that round's own preregistered verdict.

## 2. Where the definitions differ

| | R144 Arm 2 | R154 / R157a | R159 A3 | This round (primary) |
|---|---|---|---|---|
| Slot boundaries | init = first char + first bigram; fin = last char + last bigram; med = bag of interior chars; slots overlap | R144's instrument on simulator output | `split_natural_3slot`, disjoint | `split_natural_3slot`, disjoint; edge1 as sensitivity |
| Carving | `eva_words.jsonl`, one flat stream across line and page ends | simulator text | 10b, pairs within line, `brk` respected | same as R159 |
| Statistic | held-out ridge gain predicting a word type's neighbour profile, each slot alone | slot_balance (min/max of the R144 gains) of simulators | same-slot MI excess (3 diagonal cells), raw z; X = excess / H | all 9 slot-to-slot cells, per-bit X, slot ablation A_s |
| Null | type-label permutation (do slots predict context at all) | none | within-line shuffle | within-line shuffle (200 seeds) + page-block bootstrap |

## 3. Diagnostics of the earlier instruments (prereg sec. 2)

**DX-144-ORDER: R144 is not order-blind, but half of what it measures is not order.** Shuffling words within each line (30 seeds, n_perm 50) leaves this share of each R144 gain:

| R144 stream | init kept | med kept | fin kept | prereg call |
|---|---|---|---|---|
| raw chars (own loader) | 0.32 | 0.56 | 0.51 | not ORDER_BLIND |
| atomic (own loader) | 0.34 | 0.52 | 0.42 | not ORDER_BLIND |
| 10b units | 0.32 | 0.47 | 0.37 | not ORDER_BLIND |

- The part the shuffle removes, the order-dependent part, is largest for init and smallest for med (atomic: init −0.094, fin −0.082, med −0.066).
- So R144's equal weights mix two things: an order-free part, about half of the total, which carries most of the med gain; and an order part that ranks outer above middle.

**DX-144-PC: R144's middle slot hardly sees core order.** Planted carries at p 0.10 (10 seeds each), change from the unplanted base:

| Plant | init | med | fin |
|---|---|---|---|
| PC-PRE | **+0.051** | −0.005 | −0.002 |
| PC-CORE | +0.001 | **+0.004** | −0.005 |
| PC-SUF | −0.011 | +0.027 | **+0.053** |

A core plant that the head-to-head detects 30/30 times moves R144's med gain by only +0.004.

## 4. Controls (Addendum A rule; `controls_172a.json`, written before the Voynich stage)

| Control | Seeds | Gate | Result | Pass |
|---|---|---|---|---|
| PC-PRE, p 0.10 / 0.05 | 30 / 30 | ≥ 27 named | 30 / 30 OUTER(pre) | PASS |
| PC-CORE, p 0.10 / 0.05 | 30 / 30 | ≥ 27 | 30 / 30 CORE | PASS |
| PC-SUF, p 0.10 / 0.05 | 30 / 30 | ≥ 27 | 30 / 30 OUTER(suf) | PASS |
| Per-hand PCs (Hands 1-3 × 3 slots), p 0.10 | 10 each | ≥ 8 | 10/10 in all 9 | PASS |
| edge1 PCs, p 0.10 | 10 each | descriptive | 10/10 each | — |
| NC-LINE (within-line shuffled Voynich) | 30 | ≥ 28 NO_ORDER/BALANCED | 30 NO_ORDER (T z −0.24 ± 1.24) | PASS |
| NC-PAGE (within-page shuffled Voynich) | 30 | ≥ 28 | 30 NO_ORDER (T z −0.19 ± 0.93) | PASS |
| R159 PC-FACET-TAG / PC-WEAK | 10 / 10 | descriptive | 10/10 OUTER(pre) each | — |
| PC-ALL (all three slots planted) | 10 | descriptive | BALANCED 6, MIXED 3, CORE 1 | — |

Splitter recovery of the planted value: pre 0.92, core 0.89, suf 0.93.

**Why the preregistered rule failed** (`controls_172.json`: PC-PRE 9/30 with 21 MIXED, PC-SUF 24/30):
- A prefix carry leaks into every cell that contains the next word's prefix.
- Inside a word, the core shares more with the prefix than the suffix does, so the leak raised A_core above A_suf (PC-PRE mean A: pre 0.0206, core 0.0025, suf 0.0006).
- The preregistered rule compared each outer slot only with the core, so it called that pattern MIXED. Addendum A uses all three pairwise differences; nothing else changed.

**Standard controls (lag 1).** Per-bit A as pre / core / suf:

| Control | Verdict | A pre / core / suf | T z |
|---|---|---|---|
| italian_prose (Decameron) | CORE | 0.087 / 0.135 / 0.097 | +217 |
| gerard_1633 | CORE | 0.077 / 0.129 / 0.087 | +183 |
| latin_bede | TIE(core,suf) | 0.015 / 0.030 / 0.030 | +67 |
| latin_caesar | TIE(core,suf) | 0.021 / 0.046 / 0.049 | +96 |
| encrypted Bede | TIE(core,suf) | 0.015 / 0.034 / 0.035 | +68 |
| italian_dante | TIE(core,suf) | 0.072 / 0.087 / 0.086 | +173 |
| Timm-style generated | NO_ORDER | −0.002 / −0.005 / −0.001 | −2.7 |

- The expectation "prose comes out CORE" holds for Italian prose and Gerard.
- Latin and Dante tie the core with the suffix, which fits endings that agree between neighbouring words.
- In every natural text the **prefix is the weakest slot**.
- The Timm generator copies from its last 40 words, not from the neighbour, so it shows no within-line order.

## 5. Voynich head-to-head (`eval_172a.json`)

Pooled: 35,070 tokens, 30,940 lag-1 pairs. Class entropy pre 3.14, core 2.47, suf 3.11 bits.

**Per-bit cells X at lag 1** (rows: slot of word i; columns: slot of word i+1; MI z and ratio against the within-line null):

| i \ i+1 | pre | core | suf |
|---|---|---|---|
| pre | 0.0159 (z +54.4, ×4.5) | 0.0041 (+16.6) | 0.0016 (+5.4) |
| core | 0.0100 (+43.5) | 0.0052 (+14.9, ×2.1) | 0.0017 (+5.7) |
| suf | **0.0427 (+130.7, ×10.7)** | 0.0141 (+44.9) | 0.0093 (+20.4, ×2.0) |

**Ablation contributions and verdicts:**

| Run | A pre | A core | A suf | pre−core 95% CI | suf−core | pre−suf | Lag 1 | Lag 2 |
|---|---|---|---|---|---|---|---|---|
| **pooled** | 0.0743 | 0.0350 | 0.0694 | [+0.035, +0.042] | [+0.030, +0.037] | [+0.001, +0.009] | **OUTER(pre)** | BALANCED |
| Hand 1 | 0.0440 | 0.0177 | 0.0402 | [+0.020, +0.031] | [+0.015, +0.026] | [−0.002, +0.009] | TIE(pre,suf) | NO_ORDER |
| Hand 2 | 0.0951 | 0.0460 | 0.0871 | [+0.042, +0.056] | [+0.035, +0.048] | [+0.001, +0.014] | OUTER(pre) | BALANCED |
| Hand 3 | 0.0953 | 0.0470 | 0.0862 | [+0.039, +0.055] | [+0.030, +0.045] | [+0.001, +0.018] | OUTER(pre) | BALANCED |
| Hand 4 (descr.) | 0.083 | −0.003 | 0.050 | | | | TIE(pre,suf) | NO_ORDER |
| Hand 5 (descr.) | 0.067 | 0.034 | 0.073 | | | | MIXED | NO_ORDER |
| Currier A | 0.0417 | 0.0172 | 0.0372 | | | | OUTER(pre) | NO_ORDER |
| Currier B | 0.0985 | 0.0458 | 0.0889 | | | | OUTER(pre) | BALANCED |
| edge1 splitter | 0.1118 | 0.0586 | 0.0824 | | | | OUTER(pre) | MIXED |
| K = 21 | 0.0889 | 0.0434 | 0.0897 | | | | TIE(pre,suf) | BALANCED |

- **Total signal:** T z +88.0 at lag 1, +5.5 at lag 2. The order signal is a lag-1 effect.
- **Robust:** outer > core in every run.
- **Not robust:** prefix over suffix.
- **Literal ablation** (shuffle one slot alone, 30 seeds): T drops 0.064 / 0.022 / 0.062 against cell sums 0.074 / 0.035 / 0.069. Same ranking; the drops are 63-90% of the sums.
- **R159-style diagonal per bit:** pre 0.0159 > suf 0.0093 > core 0.0052. The normalisation does not change R159's ranking.
- **Preregistered rule (not certified):** OUTER(pre) pooled and in Hands 1-4; OUTER(suf) in Hand 5 and at K = 21.

## 6. Post-hoc: the word junction (descriptive, `1724_junction_posthoc.py`)

- The largest cell is suffix_i to prefix_i+1 (X 0.0427, ratio 10.7). It enters both A_pre and A_suf.
- **Without it:** pooled pre 0.032, core 0.035, suf 0.027. Hands 2 and 3 look the same (pre 0.041 / 0.043, core 0.046 / 0.047, suf 0.033 / 0.033).
- **In prose** the junction is small next to the core diagonal (Italian prose 0.023 vs 0.042; Bede 0.004 vs 0.006).
- **Not mainly a spacing artefact:** at "certain" spaces (28,477 pairs) it is X 0.038, ratio 9.5, z +113; at "uncertain" spaces (2,463 pairs) X 0.063, ratio 6.0.
- So "outer slots carry word order" is mostly "the end of one word and the start of the next are coupled across the space". This was not preregistered and needs its own round.

## 7. Reconciliation (prereg sec. 5)

- **R144:** the prereg's ORDER_BLIND call is not met. Its equal weights mix an order-free part, which carries most of the med gain, with an order part that ranks outer first, and its med slot barely responds to planted core order. R144 does not show that order is spread equally across slots. Its other finding, that slot features predict neighbour context, stands.
- **R154 / R157a: contradicted.** Their claim was an inference from simulator values their own script cannot reproduce (salted `hash()`), and the primary verdict here is OUTER.
- **R159: direction confirmed** per bit. Refinement: the strongest coupling is a cross-slot cell that R159 did not measure, and prefix over suffix is not robust.

## 8. Limits

- The Addendum A rule was written after the preregistered rule failed on a positive control, with the control means in view. It was not tuned on any Voynich number, and Voynich was run once under it.
- Slots are top-10 + OTHER. At K = 21, prefix over suffix becomes a tie; outer > core holds.
- `split_natural_3slot` carves EVA morphs. On Latin and Italian letters it cuts first letters / middle / last letters, so the prose verdicts describe that cut, not a linguistic analysis.
- Hands 4 and 5 (1,418 tokens) are descriptive only. Section and hand are confounded (Hand 3 is mostly the stars section).
