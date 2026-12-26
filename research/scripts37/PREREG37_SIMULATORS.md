> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 37 preregistration: simulator families against the Voynich fingerprint (scoreboard gate G3)

Written 2026-11-21, before any round-37 measurement. No simulator output has been compared with Voynich when this file was merged. Deviations go in a dated "Deviations" section at the end of the report, never silently.

## Why (owner's request)

the project owner wants the overlap of all findings sharpened: which kind of text-making process reproduces the most of what we have measured about the Voynich text, and which measured properties no process reproduces. In the hypothesis tournament (`docs/superpowers/specs/2026-11-18-hypothesis-tournament-design.md`) this round supplies gate **G3 Distinct**: "The method separates this contender's simulator output from the other contenders' simulator output (confusion matrix)". Issues #155, #188, #181 (scoreboard / tournament), #48.

This round makes **no decipherment claim and assigns no meanings**. A family that reproduces many metrics is a family whose output resembles the Voynich text on those numbers; that is not evidence that the manuscript was made that way.

## Data

- Skeleton: `lib10.load_corpus("voynich_running", version="10b")`, 35,070 tokens (pages, lines, paragraphs, sections, Currier, `par`, `brk`). Every simulator keeps all metadata of every token and replaces only `w` and `u`. Units are EVA glyph units (lib10 10b tokenizer) for every simulator, so glyph-level metrics are comparable.
- Voynich target: the same 35,070 tokens.
- Labels: the running skeleton has no label tokens, so the label-vs-text word-shape metric (round 18) cannot be computed for any simulator. It is listed in the profile as **not measurable in this design** and counts as not reproduced by any family (stated, not hidden).

## Simulator families and settings (22 settings, seeds 0..9 each; seed 10 is the positive-control target)

Generator seed = 37000 + 100 · setting index + seed. Where a family needs Voynich glyph material (chunk pools, slot pools), it is taken from the Voynich running text itself; this is intentional (the generators are imitations, as Timm's and Rugg's were) and it is listed as a limit.

Shared Voynich material (computed once from voynich_running 10b):
- positional chunk pools: initial = the first 1, 2 or 3 units of words; final = the last 1, 2 or 3 units; medial = interior unit n-grams of length 1-3 (words of ≥ 3 units). Each pool is frequency-weighted.
- slot pools: prefix = first unit (words of ≥ 3 units), suffix = last unit, core = the units in between (may be empty); frequency-weighted; a two-unit word is prefix + suffix, a one-unit word is suffix only.

**F1 verbose / squeezed encoding of a real language.** Source: `lib10.load_full_text` of `latin_bede` or `italian_prose`, natural word order, starting at a seed-dependent offset (wrapping around), laid word by word onto the skeleton. Each plaintext symbol gets a codebook chunk drawn without replacement from the Voynich chunk pools (frequency-weighted). With positional variants on, every symbol has three chunks (word-initial form from the initial pool, medial form from the medial pool, final form from the final pool; a one-symbol word uses the final form). Chunk length 1/2/3 with the stated probabilities.
- F1a `verbose_bede`: letters, no merge, positional on, length probabilities 0.50/0.35/0.15.
- F1b `verbose_ital`: the same on Italian prose.
- F1c `t9_bede`: letters merged into 8 keys first (seeded partition of the alphabet into 8 groups of near-equal total letter frequency), keys encoded, positional on, lengths 0.60/0.40/0.
- F1d `t9_ital`: the same on Italian prose.
- F1e `squeeze_bede`: letters merged into 8 keys, then each word cut left to right into key pairs (a final single key stays single); each pair or single gets one chunk, positional on, lengths 0.70/0.30/0.
- F1f `squeeze_ital`: the same on Italian prose.
- F1g `flat_bede`: letters, no merge, positional OFF (one chunk per letter, drawn from all pools pooled), lengths 0.60/0.40/0.

**F2 heavy-abbreviation shorthand of a Latin technical text.** Source: Pliny, Natural History, unabbreviated Latin (`ledger/sources/naibbe_2025_github/.../gaskell_bowern_2022/data/meaningful/texts/Historical - Latin - Technical - Pliny's Natural History.txt`), lowercased, a-z only, seed-dependent offset. Abbreviation (applied per word, in this order):
1. contraction: in F2b, each of the 40 most frequent words of length ≥ 4 is written as first letter + last letter + contraction mark;
2. prefix signs: per-, pro-, prae-, con-/com-, qu- at word start → one prefix sign each;
3. ending signs: -orum, -arum, -ibus, -bus, -que, -tur, -us, -um, -is, -ur, -er, -re, -am, -em, -es, -ae (longest first) → one ending sign each;
4. suspension: in F2b, words still ≥ 6 letters long are, with probability 0.5, cut to their first 3 letters + suspension mark.
Rendering: plain letters → one EVA unit each by a seeded rank match of Latin letter frequency to Voynich unit frequency (neighbouring ranks swapped at random with probability 0.3 per rank). Prefix signs → chunks from the initial pool; ending signs, contraction and suspension marks → chunks from the final pool (1-2 units, 0.6/0.4), one fixed chunk per sign per seed.
- F2a `abbr_light`: steps 2 and 3 only.
- F2b `abbr_heavy`: steps 1-4.
- F2c `abbr_gb`: the Gaskell and Bowern abbreviated Pliny (`... - Latin (Abbreviated) - Technical - Pliny's Natural History.txt`) taken as the abbreviated text, letters rendered by the same rank match, no signs.

**F3 self-citation generator (Timm and Schinner style).**
- F3a `timm_r23`: the existing generator `scripts23/sf23/nulls.py::timm_tokens` (round 1 logic: edited copy of one of the last 40 generated words), unchanged.
- New generator (F3b-e): the first line of each page is fresh words; afterwards each word is, with probability p_fresh, a fresh word, otherwise a copy of a random word from the previous k lines of the same page (words already written on the current line count as a fallback; none at all → fresh), modified by 1 edit (probability 0.7) or 2 edits (0.3). A fresh word = prefix + core + suffix drawn from the slot pools. Edit operators (equal probability, an inapplicable one is redrawn): twin substitution from the round-36 swap list (qo/o initial, ch/sh, k/t, p/f, cth/ckh, e/ee, i/ii, a/o, y/o, d/s, l/r, n/r final, either direction); prefix replace/add/drop from the slot pool; suffix replace from the slot pool.
- F3b `sc_k1`: k = 1, p_fresh = 0.10.
- F3c `sc_k3`: k = 3, p_fresh = 0.10.
- F3d `sc_k3_fresh30`: k = 3, p_fresh = 0.30.
- F3e `sc_k3_opener`: as F3c, plus every paragraph-initial word gets a gallows first unit (p, t, k, f with probabilities 0.4, 0.3, 0.2, 0.1) replacing or preceding its prefix.

**F4 table and grille generator (Rugg style).** A table of R rows × 3 columns (prefix, core, suffix), cells drawn from the slot pools (an empty prefix or core is allowed at its pool frequency). A grille has holes at row offsets (0, d1, d2) in the three columns, d1, d2 drawn once per table from 1..R-1. Word i reads rows (r, r + d1, r + d2) mod R and joins the three cells (a word that comes out empty takes the suffix cell alone).
- F4a `grille_R40_step`: R = 40, one table, r advances by 1 per word.
- F4b `grille_R40_rand`: R = 40, one table, r random per word.
- F4c `grille_R40_cell`: R = 40, step 1, a separate table (and grille) per section × Currier cell.
- F4d `grille_R15_step`: R = 15, one table, step 1.

**F5 the round-34 log simulator (known negative family).** `scripts34/common34.py::sim_log` unchanged, on the skeleton, with the seed passed in.
- F5a `log`: moon = "all", week = False (round 34 positive control).
- F5b `log_nomoon`: moon = "none".
- F5c `log_week`: moon = "all", week = True.

## The fingerprint (23 scored metrics + the 15b distance), imported functions only

Every metric is computed on the whole 35,070-token corpus by the same code for Voynich, every simulator corpus and every control.

| # | metric | source |
|---|---|---|
| M1 | h1, unit unigram entropy | `lib10.H1` |
| M2 | h2, unit conditional entropy | `lib10.H2` |
| M3 | type/token ratio | `lib10.type_token_ratio` |
| M4 | hapax share | `lib10.hapax_share` |
| M5, M6 | word length mean, sd (units) | lib10 units |
| M7 | Zipf slope (top 100 ranks) | `scripts25/m25.py::zipf_slope` |
| M8 | within-line doubling ratio: adjacent identical same-line pairs / mean over 10 within-page shuffles | `scripts19/10_doubling.py::dstats`, `common19.shuffled_wid` |
| M9 | one-glyph twin adjacency ratio: near-copy adjacent rate / mean over the same 10 shuffles | `dstats` (`near_adj_rate`) |
| M10 | line-final enriched words (count) | `scripts19/20_lineend.py::slot_enrich` (line-final mask) |
| M11 | line-initial enriched words (count) | `slot_enrich` (line-initial mask) |
| M12, M13 | qo/o and ch/sh one-glyph twin pair share (pairs / eligible types) | `scripts36/367_substitution.py::find_pairs` |
| M14, M15 | qo/o and ch/sh twin co-occurrence on the page, observed / null mean (20 within-section permutations) | `367_substitution.py::analyse` |
| M16, M17 | qo/o and ch/sh positional asymmetry: slot total-variation distance between the two sides | `analyse` (`position.slot_tv.obs`) |
| M18, M19 | slot constraint at P1 and L1: entropy of (first unit, last unit) class, observed / within-line-shuffle mean (100 permutations) | `scripts36/common36.py::t1` |
| M20 | paragraph-opener uniqueness: once-only share of paragraph-first words | `scripts14/positional/profile.py::profile_stat` (`all|P_first|once`) |
| M21 | line-first word distinctiveness (first-unit JS divergence, non-paragraph line starts) | `profile_stat` (`all|L_first_nonpi|js_first`) |
| M22 | line-last word distinctiveness (last-unit JS divergence) | `profile_stat` (`all|L_last|js_last`) |
| M23 | line-final word-end class (the -m analogue): the largest ratio, over word-final units with ≥ 30 occurrences, of the unit's share among line-last words to its share among line-middle words | `profile_stat(table=True)` shares |
| M24 | round-15b battery distance to Voynich | `scripts15/world/features.compute` on the first 34,873 tokens, `world.rank.dist` with the 15b weights (F8 weight 0) and the 15b base-pool scale; Voynich's feature vector from `results15b/battery_full.jsonl` |
| — | label-vs-text word shape | not measurable (no labels in the skeleton) |

## Scoring

- For setting s and metric k: mean m_sk and sd_sk over seeds 0..9.
- Voynich uncertainty sd_Vk: 20 random page-halves of Voynich (seeded); each half's metrics are computed by the same code; sd_Vk = sd(A − B) / 2 (the split-half estimate of the full-size sampling sd).
- **z_sk = (V_k − m_sk) / sqrt(sd_sk² + sd_Vk²).**
- **Reproduces:** |z_sk| ≤ 2. Fails otherwise. M24 is scored separately: reproduces if the mean distance ≤ tau = 1.090 (the round-15b same-language threshold).
- Setting distance: D_s = sqrt(mean_k min(|z_sk|, 10)²) over M1-M23.
- Family level: a family reproduces metric k if at least one of its settings does. The family ranking uses the **best single setting** (most metrics reproduced, ties broken by smaller D_s), because one process must reproduce the profile at once; the union over settings is reported but not used for the ranking.
- **Unreproduced metrics:** metrics that no setting of any family reproduces.
- Parameter sweet spots: within each family, the setting with the most metrics reproduced and smallest D_s, and the metrics on which the family's settings disagree.

## G3 confusion matrix

- Features: M1-M23 (z-scored by the training-set mean and sd of each metric).
- Train on seeds 0-6, test on seeds 7-9 of every setting (66 test corpora).
- Classifier: nearest setting centroid (Euclidean on standardized features), predicted family = the family of that setting.
- **G3 passes if family-level accuracy on the held-out seeds ≥ 0.80.** The 5 × 5 family confusion matrix and the setting-level accuracy are reported. Secondary (reported, not gating): leave-one-setting-out family accuracy (the classifier never sees the held-out setting), and the family a nearest-centroid classifier assigns to Voynich itself (a resemblance, not a G4 result).

## Positive controls and controls (checked before any Voynich number is quoted)

1. **Scoring positive control (planted target).** For each of the 22 settings, seed 10 is treated as the target text (its own split-half sd replaces the Voynich sd). Pass if (a) the target's own family is ranked first (best-setting rule) in ≥ 18 of 22 targets, and (b) the target's own setting reproduces ≥ 80% of M1-M23 in ≥ 18 of 22 targets. If this fails, the reproduce/fail table is reported as NOT CERTIFIED.
2. **Shuffle control.** Voynich shuffled within page (10 seeds, `lib10.shuffle_tokens`), scored as if it were a family. Expected: it reproduces the shuffle-invariant metrics (M1-M7, M12, M13) and fails the order and position metrics (M8, M9 ratio ≈ 1; M18-M23 near their null levels). If it reproduces M8, M9 or M18-M22, those metrics cannot separate order from vocabulary and are flagged.
3. **Language controls** (same code, single corpora, pseudo skeleton): `latin_bede`, `italian_dante`, `italian_prose`, substitution-encrypted Bede (`lib10.substitution_encrypt`, seed 1). Expected, from earlier rounds: Bede h2 ≈ 3.47, Italian ≈ 3.3-3.4; doubling ratio < 1 (avoidance, round 19); near-copy adjacency ratio < 1 (round 10); encrypted Bede equal to Bede on all word-level metrics. A failure is reported and the affected metric flagged.
4. The Timm fake is in the family list (F3a) and the within-page shuffle is control 2.

## Outputs

`results37/fingerprints.jsonl` (one line per corpus), `results37/voynich_splits.json`, `results37/scores.json`, `results37/confusion.json`, `results37/tables.md`, figures `results37/*.png`; report `scripts37/REPORT37_SIMULATORS.md` (verdict first; per-metric table; confusion matrix; sweet spots; limits; no meanings).

## Limits fixed in advance

- The fingerprint uses metrics already published on Voynich; the families were designed with knowledge of them (Voynich glyph pools feed F1, F2, F3, F4). "Reproduces" therefore means "can be made to reproduce", not a blind prediction.
- Ten seeds per setting give a rough sd; sd_V from split halves is an approximation.
- 22 settings are a small grid; a family that fails here may pass with other parameters. A fail is worded as "these settings fail".
- Nearest-centroid classification is used instead of the ABC random forest named in the tournament spec (stdlib + numpy rule).
