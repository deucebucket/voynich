# Round 84 preregistration: is the Currier A/B difference carried by word edges or by word cores? (refs #329, #43)

Written 2026-11-21 and merged before any round-84 statistic is computed. Source: review 2 proposal 6 (issue #329; `review/REVIEW_69_79.md` section 5; `review/parts69/PART_B_text_encodings_49_74_75_76_77.md` sections 4 and 8, test T1; `review/checks69/B/check75.py`). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Words are glyph strings; "edge" and "core" name positions in a glyph string, not morphemes. Results are numbers against controls.

## Question

Round 75 found no context-preserving rewrite with 8 or fewer prefix/suffix rules that maps Currier A onto B (rules close 14% of the gap; unrelated English vs Italian 12%). Review C8: A and B share the word-end machinery (round 74: one-glyph F1 and edge class) but differ in h2 and frequent vocabulary. This round asks where the difference sits:

- **edge respelling** (dialect or scribal spelling of the same items): the initial/final edge inventories and rates differ, the cores do not;
- **different cores** (separate tables or vocabularies over shared word-end machinery): the cores differ, the edges much less;
- **both**.

Known before this file (disclosure): round-74 edge units on pooled Voynich (initial ch, dch, q, qo, sh; final g, m, n, r, y); round-74 h2_cat A 2.72 vs B 2.42, core F1 0.33 (A) vs 0.61 (B); round-75 token counts (A 11,336, B 23,184; 49 bifolium blocks, 28 A / 21 B, none mixed; FIT/HO by block: A 5,911/5,425, B 12,859/10,325, herbal A 4,030/3,999, herbal B 1,922/1,554) and its frequent-word contrasts (chedy, shedy, qokeedy B-only; chor, cthy, cthol A-heavy). Full-text sizes: Bede 73,444, Caesar 44,570, Dante 101,602, Decameron 63,506 words. No JS divergence, overlap, rank correlation or hybrid statistic of A vs B components has been computed.

## Data

- **Voynich**: `scripts75/common75.py::voynich()` (`voynich_running` 10b, tokens with Currier A or B; fields u, pg, ln, li, lf, brk, blk = bifolium block from ZL `$Q`,`$B`, side, se, hd). FIT/HO split = round 75's (`common75.split_blocks`, seed 75), unchanged.
- **Strata**: **pooled** (all A vs all B) and **herbal** (herbal A vs herbal B: section held fixed; hand is not: herbal A is hand 1, herbal B hands 2, 3, 5). Exploratory cell: hand-3 stars A (2 pages) vs hand-3 stars B.

## Decomposition

**D74 (primary, Voynich and Voynich-based controls).** Round 74's edge rule with the round-74 pooled edge sets, fixed for every Voynich text here: I = {ch, dch, q, qo, sh}, F = {g, m, n, r, y}. A word w (units): if len(w) >= 2 and w[0] in I, the initial edge is w[0] and it is removed; then if the remainder has >= 2 units and its last unit is in F, that unit is the final edge and is removed. The rest is the **core** (always >= 1 unit). An absent edge is the symbol "-". (This is `scripts74/common74.py::strip` with the sets fixed.)

**D74x (sensitivity, Voynich only).** The same rule generalised to edge strings of 1-3 units: a string s is an initial (final) edge if, over words longer than s, it occurs >= 100 times and >= 70% of its occurrences are word-initial (word-final); longest match wins; the sets are derived once on pooled A+B. Reported for the pooled Voynich pair only; it does not enter the verdict.

**DL (language controls).** The round-74 rule finds no edge units in Bede (round 74 Part B), so letter texts get a ground-truth decomposition: no initial edge; the final edge is the longest match from a fixed ending list, provided >= 2 letters of core remain.
- Latin list: ibus, orum, arum, ntur, unt, ant, ent, int, tur, mus, tis, que, ium, ius, ior, ae, am, as, em, es, im, is, os, um, us, ur, nt, it, at, et, ii, ij, a, e, i, o, u.
- Italian list (reference pair only): mente, zione, zioni, ando, endo, are, ere, ire, ato, ata, ati, ate, ito, ita, ono, ava, eva, iva, ano, no, mo, te, va, a, e, i, o.
The language controls therefore test the measuring stage (divergences, swap, classification) given a correct decomposition; the Voynich planted controls test the whole pipeline including D74. The initial-edge statistics are vacuous (all "-") for DL texts.

## Statistics

For a pair X vs Y (X = A, Y = B for Voynich), token distributions of five components: **I** (initial edge), **F** (final edge), **IF** (the joint edge configuration (I, F)), **core**, **word**.

- **JS_k**: Jensen-Shannon divergence (base 2) between X and Y for component k.
- **Null (label permutation by bifolium block)**: the X/Y labels are permuted across the blocks of the stratum, number of X blocks fixed; every token takes its block's label. **100 seeds** (8400-8499). For each k: null mean, sd, z = (obs - mean)/sd, ratio obs/mean, and the excess **E_k = JS_k - null mean**.
- **E_edge|core** (same cores, different edges): over cores with >= 5 tokens in X and >= 5 in Y, the token-weighted mean (weights = pooled count) of the JS between the (I, F) distributions of that core in X and in Y; same null.
- **Ratio R = E_IF / E_core** (excess bits carried by the edge configuration over excess bits carried by the core).
- **Chain-rule shares** (descriptive): JS of the word = JS(core) + the edges-given-core term (exact chain rule for the divergence to the mixture), so S_core = E_core / E_word and S_edges = E_IF / E_word.
- **Descriptive, each with its null z**: token-weighted overlap sum_v min(p_X(v), p_Y(v)); Jaccard of types with >= 5 tokens on a side; Spearman rho of X and Y counts over the union of the 50 most frequent types of each side (all types for I, F, IF). Joint: number of (I, F) combinations attested (>= 5 tokens) in X only, Y only, both.

**Component rule.** A component *differs* if z >= 3, obs exceeds all 100 null values and it passes Holm (below). Classification:
- **EDGE** if IF differs and (core does not differ, or R >= 3);
- **CORE** if core differs and (IF does not differ, or R <= 1/3);
- **BOTH** if both differ and 1/3 < R < 3;
- **NONE** if neither differs.

## Swap test (hybrid texts)

Built on HELD-OUT pages from conditionals fitted on FIT pages. Source side S (its HO tokens, in reading order with their lines), target side T.
- **Edge-swap hybrid H_E**: keep each S token's core; draw (I, F) from P_T-FIT(I, F | core) if that core has >= 3 T-FIT tokens, else from P_T-FIT(I, F | last unit of the core) if >= 3, else from P_T-FIT(I, F).
- **Core-swap hybrid H_C**: keep each S token's (I, F); draw the core from P_T-FIT(core | I, F) if >= 3 tokens, else P_T-FIT(core | F), else P_T-FIT(core).
- The word is I + core + F ("-" omitted). **10 sampling seeds** (8410-8419); mean and sd reported.

Five metrics against the T-HO text: (1) **h2_cat** (`lib10.bigram_conditional_entropy` of the concatenated units); (2) **one-glyph boundary F1** (round 74's `common74.f1_summary`, 10 folds); (3) **vocabulary**: JS of word-type distributions; (4) **line start**: JS of the (first unit, min(length, 6)) distribution of line-initial words; (5) **line end**: JS of the (last unit, min(length, 6)) distribution of line-final words.

**Closure** of the S-to-T gap by a hybrid H: scalar metrics c = (m(S) - m(H)) / (m(S) - m(T)); distance metrics c = 1 - d(H, T) / d(S, T). A metric is used only if its S-T gap is at least 2 times the T-FIT vs T-HO gap (otherwise "no gap", dropped and listed). **Delta = mean over used metrics of (c_E - c_C)**, computed for both directions (A to B and B to A) and averaged.

**Swap rule**: **EDGE** if Delta >= +0.25; **CORE** if Delta <= -0.25; **MIXED** otherwise. Every closure is reported per metric and direction.

## Holm family

Voynich, 10 tests: z of JS_I, JS_F, JS_IF, JS_core and E_edge|core against the block-permutation null, in the pooled and herbal strata. One-sided p from the normal tail of z (100 seeds cannot reach Holm thresholds empirically); the empirical rank is reported next to each. Holm at alpha 0.05. The swap test is a classification calibrated by the controls, not a hypothesis test, and carries no p.

## Controls (same code; controls are laid onto the real Voynich skeleton, so blocks, FIT/HO and lines are the Voynich ones)

Language texts are laid word by word onto the real Voynich A positions (text X) and B positions (text Y) in reading order (`common75.relayer`), so the bifolium null and the FIT/HO split apply unchanged.

**Positive controls (must be classified as stated, by the component rule and by the swap rule).**
- **PC-E (edge respelling on Voynich, D74; expect EDGE).** Currier A pages only; A blocks halved within FIT and within HO (seed 7520, round 75's PC-V split) into A1 (X) and A2 (Y). On A2 every word's edges are respelled: initial ch -> sh, sh -> qo, qo -> ch; final y -> n, n -> r, r -> y. Cores unchanged.
- **PC-C (core respelling on Voynich, D74; expect CORE).** Same A1/A2. On A2, 50% of core types (md5 hash of the core) are respelled type-consistently: one unit at a hash-chosen position is replaced by a hash-chosen unit from the core inventory excluding I and F units. Edges unchanged.
- **PC-LE (Latin, endings differ; DL; expect EDGE).** X = Bede from word 0; Y = Bede from word 30,000, final edges respelled medieval-style: -ae -> -e, -ii -> -ij, -is -> -es. Cores unchanged.
- **PC-LC (Latin, stems differ; DL; expect CORE).** X = Bede from 0; Y = Bede from 30,000 with 50% of core types (hash) enciphered by a letter substitution (seed 1); endings unchanged.
- **PC-LS (two Latin texts sharing one morphology, different subject vocabulary; DL; expect CORE by the component rule).** X = Bede from 0, Y = Caesar from 0 (both v -> u, j -> i). Swap result reported, not required.

**Negative controls (component rule must give NONE).** NC-AA: A1 vs A2 unplanted. NC-BB: B blocks halved within FIT and HO (seed 7521) into B1 vs B2.

**Reference rows (no pass rule).** PC-B (PC-E plus PC-C; both planted). PC-V (round 75's four-rule plant on A2). S-enc: Bede from 0 vs whole-word substitution-encrypted Bede from 30,000 (seed 1). Italian: Dante vs Decameron (Italian list). NC-T: Timm generator twice, `sf23.nulls.timm_tokens` on the A tokens (seed 8440+s) and on the B tokens (8460+s), s = 0-9, D74, classified per seed. Shuffled Voynich: within-page token shuffle (seeds 8480-8489); the component statistics are invariant to it by construction (checked); its swap Delta is reported.

The five standard controls enter as: Bede (PC-LE, PC-LC, PC-LS), Dante (Italian reference), substitution-encrypted Latin (S-enc), Timm (NC-T), shuffled Voynich (above).

If a positive control is misclassified or a negative control is not NONE, that instrument (component rule or swap rule) is "not certified" and cannot carry the verdict.

## Verdict rules (pooled stratum)

- **EDGES CARRY THE A/B DIFFERENCE** (edge respelling favoured): component rule EDGE and swap rule EDGE, both certified.
- **CORES CARRY THE A/B DIFFERENCE** (different cores / separate tables favoured): component CORE and swap CORE.
- **BOTH**: component BOTH and swap MIXED.
- **NO DIFFERENCE**: component NONE.
- Disagreement between the two instruments, or an uncertified instrument: **INCONCLUSIVE**, with both readings reported.

**Section held fixed.** The herbal stratum is run the same way. Same label as pooled: "holds with section fixed (hand not fixed)"; different label: "section-dependent". Hand-3 stars A vs B (exploratory): component JS with a page-level label permutation (100 seeds), no Holm, no verdict.

D74x (pooled) is reported beside the verdict; if it gives a different component label the verdict is marked "decomposition-dependent".

## Outputs

`scripts84/common84.py` (decomposition, divergences, nulls, hybrids), `scripts84/840_run.py` (all pairs, strata, controls; at most 2 worker processes, `nice -n 10`, CPU only), `results84/ab_edges_cores.json`, report `scripts84/REPORT84_AB_EDGES_CORES.md` (verdict first; controls; tables; limits; no meanings).
