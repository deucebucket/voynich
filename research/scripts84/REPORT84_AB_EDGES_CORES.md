# Round 84: is the Currier A/B difference carried by word edges or by word cores? (issues #329, #43)

Preregistered in `scripts84/PREREG84_AB_EDGES_CORES.md` (PR #343, merged before any round-84 number). Code: `scripts84/common84.py`, `scripts84/840_run.py`. Results: `results84/ab_edges_cores.json`, log `results84/run840_log.txt`. CPU only, 2 processes, `nice -n 10`. No meanings are assigned. "Edge" and "core" are positions in a glyph string.

## Verdict

- **Preregistered verdict: INCONCLUSIVE (instruments not certified).** Two things failed. The swap test misclassified its edge positive control (PC-E gave MIXED) and the Latin ending control (PC-LE gave CORE). The component test misclassified PC-LE as BOTH. The PC-LE failure is a design error in the control: as preregistered, its X and Y were different Bede passages, so their cores differ by passage vocabulary before any respelling.
- **Component reading (certified after deviation D1, which fixes the PC-LE layout): the A/B difference sits in the cores.** With the round-74 single-glyph edges, every one of 8 controls is classified correctly. Voynich A vs B:
  - Core JS excess 0.213 bits (z +24.7), against 0.038 for the edge configuration (z +18.4). Ratio R = 0.18.
  - The cores carry 86% of the word-level excess divergence; the edge configuration carries 15%.
  - The core frequency ranks barely agree (Spearman 0.12 against a null of 0.82). The edge ranks agree closely (initial 0.94, final 0.89).
  - The edges also differ beyond the null, so the label is CORE because R <= 1/3, not because the edges match. That includes how the same core takes edges: E_edge|core z +25 over 192 shared cores.
- **Section held fixed (herbal A vs herbal B): same label, CORE** (R 0.19; core z +11.5, edges z +8.1). The initial-edge distribution does not differ in herbal (z +1.0, fails Holm). Hand is not fixed: herbal A is hand 1, herbal B hands 2, 3 and 5. The hand-3 stars cell (exploratory, page null) is also CORE (R 0.14).
- **Decomposition-dependent.** With multi-glyph edges (D74x: edge strings of up to 3 glyphs such as qok-, ot-, -edy, -dy, -aiin) the same pair is BOTH: R 1.98, edges carry 73% of the excess and cores 37%. So the round-74 edge glyphs (ch, dch, q, qo, sh / g, m, n, r, y) are not where A and B differ. Much of the difference sits in glyph runs next to them, which a single-glyph edge rule counts as core.
- **What this removes and what it leaves.** A respelling of the ten round-74 edge glyphs (a "dialect" difference in prefixes and suffixes alone) cannot account for A vs B: it would carry at most 15% of the divergence. This extends round 75, which found no context-preserving rewrite with 8 or fewer edge rules. Still open:
  - separate cores or tables over shared single-glyph edges (favoured by the component reading);
  - a difference spread over longer word-initial and word-final glyph runs (D74x);
  - hand.
- **Swap test: not certified in any form.** The vocabulary metric points the same way as the component reading: putting B's cores into A text closes 75-81% of the vocabulary gap, putting B's edges in closes 7-23%. But the composite swap label is unstable. It flips with the closure formula, and the negative controls get EDGE or CORE labels from noise.

## Data

`voynich_running` 10b, Currier A 11,336 tokens, B 23,184. 49 bifolium blocks (28 A, 21 B). FIT/HO split as in round 75 (seed 75). Herbal: A 8,029 tokens (24 blocks), B 3,476 (8 blocks). D74 edges fixed from round 74: initial ch, dch, q, qo, sh; final g, m, n, r, y. Joint edge configurations attested (>= 5 tokens): 27 in both, 2 A-only (dch|n, dch|r), 1 B-only (q|n).

## Controls

Component rule: EDGE if the edge configuration differs (z >= 3, above all 100 permutations, Holm) and (cores do not, or R >= 3); CORE if the cores differ and (edges do not, or R <= 1/3); BOTH otherwise when both differ; NONE if neither does.

| control | expected | component | R | E_IF (z) | E_core (z) | swap (D2 formula) | swap (prereg formula) |
|---|---|---|---|---|---|---|---|
| PC-E Voynich edges respelled (A1 vs A2) | EDGE | **EDGE** | 3.86 | 0.051 (12.2) | 0.013 (1.4) | EDGE (+0.33) | MIXED (-0.07) |
| PC-C Voynich cores respelled (50% of core types) | CORE | **CORE** | 0.00 | -0.001 (-0.2) | 0.423 (17.5) | CORE (-0.81) | CORE (-0.79) |
| PC-LE Latin endings -ae/-ii/-is respelled (D1 layout) | EDGE | **EDGE** | inf | 0.050 (34.9) | -0.001 (-0.2) | EDGE (+0.29) | EDGE (+0.64) |
| PC-LC Latin stems enciphered, endings kept (D1) | CORE | **CORE** | 0.00 | -0.001 (-1.0) | 0.337 (36.5) | CORE (-1.10) | MIXED (-0.12) |
| PC-LS Bede vs Caesar (one morphology, two vocabularies) | CORE | **CORE** | 0.07 | 0.015 (20.6) | 0.211 (24.2) | CORE (-0.46) | CORE (-0.35) |
| NC-AA A halves | NONE | **NONE** | - | -0.001 (-0.2) | 0.013 (1.4) | MIXED (-0.10) | CORE (-0.50) |
| NC-BB B halves | NONE | **NONE** | - | -0.003 (-1.1) | -0.007 (-0.8) | CORE (-1.34) | CORE (-1.34) |
| NC-L Bede unplanted (D1 layout) | NONE | **NONE** | - | -0.001 (-0.9) | -0.001 (-0.2) | EDGE (+0.28) | EDGE (+0.56) |
| PC-LE as preregistered (two passages) | EDGE | BOTH (fail) | 0.55 | 0.049 (40.7) | 0.089 (15.1) | CORE | CORE |
| PC-LC as preregistered | CORE | CORE | 0.01 | 0.005 (11.4) | 0.396 (36.8) | CORE | CORE |
| PC-B (edges + cores planted; reference) | - | CORE | 0.12 | 0.051 (12.2) | 0.423 (17.5) | CORE | CORE |
| PC-V (round-75 four-rule plant; reference) | - | BOTH | 0.53 | 0.125 (13.8) | 0.234 (13.9) | MIXED | MIXED |
| S-enc (whole-word substitution; reference) | - | BOTH | 0.79 | 0.522 (43.8) | 0.659 (40.0) | EDGE | CORE |
| Italian: Dante vs Decameron (reference) | - | CORE | 0.15 | 0.023 (33.6) | 0.155 (24.9) | MIXED | CORE |
| NC-T Timm twice, 10 seeds (reference) | - | NONE 7, CORE 3 | | | | | |
| Shuffled Voynich, 10 seeds | invariant | identical to Voynich (checked) | | | | CORE in 10/10 (-0.50 to -0.98) | |

- The component rule is certified once D1 is applied (8/8).
- The swap rule as preregistered fails PC-E and PC-LE (and PC-LC with the preregistered formula).
- With the D2 closure formula the swap passes all four positive controls. But its added negative controls fail: NC-BB gives CORE and the unplanted Bede NC-L gives EDGE (+0.28, as large as PC-LE's +0.29). So the swap label can come from noise, and it is not certified.
- PC-B shows the R scale at work: when both edges and cores are rewritten, the core change (more bits) dominates and R falls to 0.12. The Voynich R 0.18 is of that kind. It means "edges differ too, but carry far fewer bits", not "edges identical".

## Tables

### Per-component divergence, Voynich A vs B (D74; 100 bifolium label permutations)

| stratum | component | JS | null mean | excess | z | overlap (null) | Spearman (null) |
|---|---|---|---|---|---|---|---|
| pooled | initial edge | 0.0128 | 0.0015 | 0.0113 | 10.3 | 0.918 (0.968) | 0.943 (0.978) |
| pooled | final edge | 0.0228 | 0.0017 | 0.0211 | 16.9 | 0.838 (0.962) | 0.886 (0.998) |
| pooled | edge configuration (I,F) | 0.0422 | 0.0039 | 0.0383 | 18.4 | 0.822 (0.948) | 0.950 (0.988) |
| pooled | core | 0.3702 | 0.1572 | 0.2130 | 24.7 | 0.458 (0.730) | 0.115 (0.824) |
| pooled | word | 0.4707 | 0.2234 | 0.2473 | 24.4 | 0.371 (0.656) | -0.240 (0.699) |
| pooled | edges given shared core | 0.1381 | 0.0507 | 0.0874 | 25.3 | 192 shared cores | |
| herbal | initial edge | 0.0041 | 0.0023 | 0.0018 | 1.0 | 0.945 (0.961) | 0.943 (0.961) |
| herbal | final edge | 0.0266 | 0.0042 | 0.0224 | 7.4 | 0.834 (0.941) | 0.886 (0.912) |
| herbal | edge configuration | 0.0441 | 0.0095 | 0.0346 | 8.1 | 0.795 (0.919) | 0.927 (0.972) |
| herbal | core | 0.4127 | 0.2325 | 0.1802 | 11.5 | 0.421 (0.650) | 0.084 (0.673) |
| herbal | word | 0.5471 | 0.3380 | 0.2091 | 11.4 | 0.319 (0.540) | -0.218 (0.561) |
| herbal | edges given shared core | 0.1976 | 0.0849 | 0.1127 | 10.8 | 72 shared cores | |

R (E_IF / E_core): pooled 0.18, herbal 0.19. Shares of word excess: core 0.86 / 0.86, edge configuration 0.15 / 0.17. Overlap and Spearman are token-weighted overlap and the rank correlation over the union of each side's top-50 types (all types for edges).

Holm (10 tests, one-sided normal-tail p): 9 pass. The exception is herbal initial edge (p 0.17).

### D74x (multi-glyph edges; sensitivity, pooled)

Edge excess 0.180 (z 25.5), core 0.091 (z 20.6), R 1.98, shares edges 0.73 / core 0.37: **BOTH**. The D74x inventory holds 67 initial strings (qo, qok, ot, ok, ch, cho, sh, ...) and 61 final strings (y, dy, edy, eey, aiin, ain, ar, or, ol, ...). It was derived on pooled A+B by the round-74 thresholds.

### Hybrid swap, Voynich (built on HO pages from FIT conditionals, 10 seeds)

Closure of the S-to-T gap (D2 formula; 1 = hybrid matches the target). E = S cores + target edges, C = S edges + target cores.

| stratum, direction | h2 E / C | F1 E / C | vocabulary E / C | line start E / C | line end E / C | metrics used | Delta (D2) | Delta (prereg formula) |
|---|---|---|---|---|---|---|---|---|
| pooled A to B | -0.23 / 0.29 | -0.06 / -2.56 | 0.12 / 0.75 | -0.66 / -1.36 | -0.43 / 0.33 | h2, voc, ls, le | -0.30 | -0.26 |
| pooled B to A | 0.81 / 0.89 | -4.19 / -0.50 | 0.07 / 0.81 | -0.62 / -0.67 | -0.14 / 0.25 | h2, f1, le | -1.39 | +2.05 |
| herbal A to B | -0.33 / 0.40 | 0.43 / -0.98 | 0.23 / 0.75 | -4.56 / -8.20 | -5.63 / -0.07 | h2 | -0.72 | -0.72 |
| herbal B to A | 0.87 / 0.81 | 0.46 / 0.30 | 0.12 / 0.61 | -0.12 / -0.48 | 0.13 / 0.21 | h2, f1, ls, le | +0.13 | +0.36 |

Swap labels: pooled CORE (D2, -0.84) and EDGE (prereg formula, +0.90); herbal CORE (D2, -0.30) and MIXED (prereg, -0.18). Neither form is certified.

- The sign flips come from the one-glyph F1. Its A-B gap (0.005) is far smaller than the hybrid distortion, and the preregistered formula rewards overshooting.
- The vocabulary closure is the one metric that reads the same in every row: B cores (or A cores) move the vocabulary 0.61-0.81 of the way, edges 0.07-0.23.
- h2 is closed about equally by either swap in the B-to-A direction (0.81-0.89).

## Deviations (dated 2026-11-21)

All deviations were decided on control results only, before any Voynich round-84 number was printed.

- **D1 (language control layout).** As preregistered, PC-LE and PC-LC put Bede words 0+ on A positions and Bede words 30,000+ on B positions. Two passages of one text differ in vocabulary, so PC-LE's cores differ by construction (core z +15.1), and it was classified BOTH. Corrected: one Bede stream is laid over the skeleton in block chunks in a seeded random block order (seed 84). Only the planted change then separates X from Y. NC-L (the same layout unplanted) was added as a negative control. Both versions are in the JSON (`PC-LE_prereg`, `PC-LC_prereg`).
- **D2 (closure formula).** The preregistered scalar closure (m(S) - m(H)) / (m(S) - m(T)) rewards overshoot (F1 closures of +2 to +6). Corrected: 1 - |m(H) - m(T)| / |m(S) - m(T)|. Distance closures are measured against the attainable floor d(T-FIT, T-HO). Both formulas are reported. Negative swap controls (NC-AA, NC-BB, NC-L must not get EDGE or CORE) were added as a requirement; they fail.
- **D3 (tried and dropped).** An in-sample swap (all tokens, the noise reference being the procedure's own distortion) was tried on controls. It misclassified PC-E (MIXED) and gave NO GAP for PC-LE, so it was not used. The option stays in `common84.swap_direction(insample=True)` and is not run.
- **Bug fixed before the final run.** DL endings were first treated as single units in reassembled hybrid words. They are now split into letters. This affected only swap hybrids of language controls.
- **Controls' Holm.** The prereg named only the Voynich Holm family. Each control uses Holm over its own 5 component tests (I, F, IF, core, edges given core).
- **Zero-gap guard.** A swap metric with zero S-T gap is not used. This happened for Timm and shuffled pairs.

## Limits

- **Hand.** A is hand 1 throughout. Herbal holds section, not hand. The hand-3 stars cell (2 A pages, page-level null) is small.
- **The CORE label depends on what counts as an edge.** With single-glyph edges the core is most of the word and holds most of the bits. With up to 3-glyph edges the split is BOTH. R compares excess bits, so a component that holds more information can dominate even when both differ (PC-B shows this).
- **The edges do differ.** The initial and final edge rates differ in A vs B (pooled z +10 and +17), and the same cores take different edges (z +25). The finding is that the edges carry about a sixth of the divergence, not none.
- **Language controls use a ground-truth ending list (DL),** not the round-74 rule, which finds no edges in Latin. They certify the measuring stage. Only the Voynich plants (PC-E, PC-C) test the D74 decomposition end to end.
- **The swap test is not certified.** Its FIT/HO split mixes sections, so the target's own FIT-vs-HO gap is often as large as the A-B gap on h2, F1 and line metrics.
- **The block null does not model smooth drift through the book.** A and B also occupy different stretches of the manuscript. NC-AA and NC-BB (halves by blocks) behave as the null.

## Outputs

`results84/ab_edges_cores.json`: per pair, component statistics with nulls, swap closures per direction, metric and seed summary, fallback tiers, classifications, control checks (prereg and corrected), Holm, verdicts.
