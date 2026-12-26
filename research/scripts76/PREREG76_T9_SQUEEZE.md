> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 76 preregistration: many-to-one (T9) squeeze sweep of Latin and Italian, with held-out halves (issue #155)

Written 2026-11-21 and merged before any round-76 number is computed. Refs #155 (constrained search with held-out pages; T9 comment), registry entry `hypotheses/registry/many-to-one-t9-squeeze.yaml`, the independent review `review/REVIEW_37_68.md` (the "N of 23" count is void; per-metric distances with the Voynich self-ceiling are used instead, as in `review/fixes/rescore_ceiling_53_54_58.py`), and the outside audit `docs/review/gemini_audit_2026-11-21.html` (its "frequency-aware many-to-one joint-fit sweep" proposal is treated as a suggestion; no number it quotes is used). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. A partition is a statistical setting, not a key to a reading. Results are numbers against controls.

## The owner's hypothesis (verbatim)

the project owner (issue #155 comment): [project hypothesis, see Research Questions in the ledger]

the project owner (round-76 brief): [project hypothesis, see Research Questions in the ledger]

Read here as: (1) the script could be a many-to-one code in which each glyph stands for several letters (a phone keypad: few keys, many letters), and (2) the ambiguity could be resolved by the first ("proceeding") or last ("ending") letter of each word being written unsqueezed or from a separate set of signs.

## Known before this file (disclosure)

The issue #155 one-run probe (Bede, random partitions, 10 seeds; h2 2.83 / 2.50 / 2.23 at 12 / 8 / 6 keys against Voynich 2.58; doubling at most 1.3 per 1000 against 8.0; type/token 0.28-0.25 against 0.212). The second #155 probe (technical prose, plain and 8-key: doubling far below its shuffle). Round 37 F1 `t9_bede` (8-key merge with positional chunks: h2 2.61-2.66, doubling ratio 0.06-0.6). Round 74 prereg (boundary F1 definition; K43 one-glyph F1 0.86 for Voynich, Bede 0.26, Dante 0.00). No round-76 statistic has been computed by the author of this round.

## Data

- **Voynich**: corpus 10b `voynich_running`, units by the round-44 tokenizer (`scripts44/lm44.py::tokenize_r1`, lib10.MULTI greedy, `@NNN` and `'` single units). Used for every metric below except the line-grammar part (which uses the 10b unit field `u`, as round 53).
- **Voynich halves (primary split)**: pages in manuscript order; strata = (section, Currier); inside each stratum the 1st, 3rd, 5th ... page goes to **FIT**, the 2nd, 4th ... to **EVAL**. The round-53 quire split is not used as the primary split because it is also a section split (review problem 1).
- **Source texts**: `lib10.load_full_text` (full cleaned texts, natural order), words lowercased with non-[a-z] removed (as `lm44._load_words`). Latin = `latin_bede`, Italian = `italian_dante`. Latin texts folded v->u, j->i (`lib10` rule for cross-text work), applied to Bede and Caesar alike. Units = letters.
- **Text halves**: first half of the words = **FIT text**, second half = **held-out text**.
- **Laying on the skeleton**: a candidate text half is laid in running order onto the Voynich half's own tokens (pages, lines, `brk` flags kept; only the word changes), starting at its first word, so every candidate on a half has the Voynich half's token count and line layout.

## Squeeze settings

A partition maps each letter of the source alphabet to one of K keys (every key used), K = 6, 7, ..., 14. A word is the sequence of its letters' keys. Variants:

- **plain**: every letter squeezed.
- **d_first** (the project owner's first-letter fix): the word's first letter is written unsqueezed as a symbol from a separate alphabet (one symbol per letter, distinct from the keys); the remaining letters are squeezed.
- **d_last** (the project owner's ending-letter fix): the same with the word's last letter.
(A one-letter word is all edge: it is written in the separate alphabet in both d variants.)

Partition families (in the d variants the partition covers the interior letters only):

- **(a) random**: 30 random surjective partitions per K (each letter to a uniformly random key, redrawn until all K keys are used). This is also the null distribution of partitions (30 seeds).
- **(b) frequency-balanced**: 30 per K. Start from a random surjective partition; repeatedly apply the single-letter move or two-letter swap that most reduces the variance of the key totals (letter counts of the FIT text) until no move improves it.
- **(c) optimized**: simulated annealing on the FIT text against the target's FIT half, minimising the joint distance J below. Moves: move one letter to another key (keeping every key non-empty), probability 0.7, or swap two letters on different keys, 0.3. 1500 steps per restart, temperature geometric from 0.5 to 0.005; two restarts, one from the best-FIT (b) partition and one from the best-FIT (a) partition; the best partition seen is kept.

Within (a) and (b) the **selected** partition is the one with the lowest FIT J; its held-out values are reported next to the median and minimum held-out J of all 30.

**Best K per variant and language**: the K whose (c) partition has the lowest FIT J. Held-out values are reported at that K, and for every K (the argmin of held-out J is reported as a secondary number).

## Metrics (all invariant to renaming symbols)

1. **h2**: plug-in H(X2|X1) over the concatenated unit stream with no separator (`lib10.H2`, round-1 definition).
2. **wl**: mean units per word.
3. **ttr**: mean types/tokens over consecutive non-overlapping windows of 2000 tokens (final partial window dropped). Windows remove the size dependence of the plain ratio; the plain ratio is reported beside it.
4. **hapax**: mean share of types occurring once (`lib10.hapax_share`) over the same windows.
5. **dbl**: same-line doubling, adjacent identical words per 1000 usable same-line adjacent pairs (`lib10.adjacent_identical_rate(tokens, within="line")` x 1000).
6. **F1**: one-glyph boundary F1, exactly the round-44 / round-74 definition (rank recoding with `lm44.rank_map`, stream `w1 _ w2 _ ...`, `lm44.fold_split` 10 folds, `lm44.KN(train, 2)`, boundary predicted when P(boundary | previous symbol) > 0.5, `lm44.boundary_stats`), **mean over the 10 folds**. A vectorised version is used only if it reproduces `lm44.KN(train, 2)` F1 exactly (to 1e-9) on Voynich, Bede and Dante, folds 0 and 5; the check is logged.
7. **edge**: positional edge lock-in. Over words of at least 2 units, each unit occurrence gets a position class P in {first, interior, last}; edge = I(U; P) / H(P), plug-in, in [0, 1].

Reported beside them, not in J: h1, unit inventory, plain type/token, doubling ratio against 10 within-page word shuffles (seeds 7650-7659), same-line one-edit (near-copy) adjacency rate.

## Distances and the Voynich self-ceiling

- **Yardstick s_m(h)**: for each Voynich half h and metric m, 20 random page halvings of that half (seeds 7620-7639); s_m(h) = sd(A - B) / 2 (as round 53).
- **Per-metric distance** of a candidate x to target half h: z_m = (x_m - T_m(h)) / s_m(h), signed. No simulator seed sd enters the denominator (review fix).
- **Joint distance** J = sqrt(mean over the 7 metrics of min(|z_m|, 10)^2). J ranks settings; no count of "metrics reproduced" is used anywhere.
- **Own-half distance (self-ceiling)**: z_own,m = (V_m(FIT) - V_m(EVAL)) / s_m(EVAL) and J_own.
- A candidate **matches** metric m on held-out if |z_m| <= max(2, |z_own,m|).

For the positive-control and negative targets the target values replace V; the yardstick stays the Voynich s_m; the own-half allowance uses that target's own FIT vs EVAL.

## Positive control (gate)

Target = **Caesar** (`latin_caesar`, folded) squeezed with a known 9-key random partition (seed 7609), first half laid on the Voynich FIT skeleton and second half on the EVAL skeleton. The full plain-variant search (a, b, c, all K) is run on it with Bede as the source text, exactly as for Voynich.
**Pass**: the FIT-selected best K of (c) is in {8, 9, 10} (exactly 9 reported as a strong pass), and that setting matches the target on held-out on all five verdict metrics (h2, wl, ttr, dbl, F1). Also reported: its held-out J against the Voynich J_own.
If the gate fails, no positive Voynich verdict is possible, and a negative one is limited to the metrics the control matched.

## Negative controls and instrument checks

- **N1 within-page word-shuffled Voynich** (`lib10.shuffle_tokens(..., "within_page", 7640)`, each half): (i) as a candidate against Voynich EVAL: **instrument check** dbl z <= -3 (the doubling metric detects word order; if not, dbl is reported as uninformative); (ii) as a target for the plain Bede search, all K.
- **N2 Timm-style fake** (`sf23.nulls.timm_tokens(voynich, 8)`, as round 44): as a candidate against Voynich EVAL, and as a target for the plain Bede search, all K.
- **Plain Bede, plain Dante and substitution-encrypted Bede** (`lm44.encipher`, seed 1) as candidates. **Pipeline check**: encrypted Bede equals plain Bede on all 7 metrics (to 1e-12).
- **Specificity**: if the best squeeze matches N1 or N2 on all five verdict metrics as well as it matches Voynich, any Voynich match is reported as not specific.

## Overfitting guard

For each variant and language at its best K: the (c) partition's held-out J must be below the held-out J of the FIT-selected (b) partition. If (c) wins on FIT but not on held-out, the optimization is reported as overfitting and (b) is the reported setting. Also reported: where (c)'s held-out J falls in the 30-partition (a) null (rank, z).

## Line grammar (round 53, closed lines)

Each variant x language best setting (6 settings) is run through the round-53 line grammar with the `LG_abbr` rule set (TW LS ALT LE; no J, as for running text): `scripts53/sim53.py::generate` reused unchanged, with its skeleton, line list and word stream redirected to the Voynich EVAL half and the squeezed held-out text (each line takes its own random chunk of running text, so lines are closed). Line tables from `common53.fit_tables` on the Voynich **FIT** half (this round's split); the four calibrated scalars from `results53/fit.json` (`calibrated.abbr`; disclosed small leak, they were set on the round-53 quire FIT half). Keys are named by Voynich units for this part only: key of frequency rank r (FIT text) = Voynich FIT unit of rank r (10b `u`, `@` codes and `'` excluded); in d_first (d_last) the separate-alphabet symbols are named by the Voynich FIT word-initial (word-final) units by rank, skipping units already used. 10 seeds (7660-7669).
Reported on the EVAL half, against Voynich EVAL with s_m from the same 20 halvings and the own-half allowance: Y1-Y7 (`common53.ymetrics`), M10, M11, M20-M23 (`common37.fingerprint`), and the 7 metrics above after the line grammar. Descriptive; no count.

## Verdict rules (fixed now)

For the main target (Voynich), per variant x language, at the FIT-selected best K of the reported family ((c), or (b) if the overfitting guard fails):

- **Matches the profile**: held-out match on h2, wl, ttr, dbl and F1, with the positive control passed. Specific only if the specificity rule does not fire.
- **Triangle only**: held-out match on h2, wl and ttr, but not on dbl and/or F1 (named).
- **Fails the triangle**: no match on at least one of h2, wl, ttr (named).
- **Inconclusive**: positive control failed (then only the metrics the control matched are read).

Round verdict = the best category reached by any variant x language, with the failing metrics named. The registry entry is updated with it (gates G2-G5 as the evidence allows).

## Outputs

`scripts76/common76.py` (data, squeeze, metrics, distances), `761_calibrate.py` (Voynich halves, yardstick, own-half, controls, instrument checks), `762_sweep.py` (a/b/c sweep on all targets), `763_linegrammar.py`, `764_verdict.py` (tables, verdict). Results in `results76/` (new files only). Report `scripts76/REPORT76_T9_SQUEEZE.md`. CPU only, at most 3 processes, `nice -n 10`. No network calls. Python 3 stdlib + numpy.
