# Round 75 preregistration: Currier A/B rewrite mapping (refs #43, #188)

Written 2026-11-21 and merged before any round-75 statistic is computed. Suggested by an outside audit (`docs/review/gemini_audit_2026-11-21.html`, "Currier A/B Suffix-Substitution Bijection Test"); every number that audit quotes is re-measured here, not copied. Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Words are glyph strings. Results are numbers against controls.

## Question

High-frequency Currier B words (chedy, shedy, qokeedy, otedy) are nearly absent from Currier A, and A has its own frequent forms (chor, shor, cthy, cthol). Are A and B **two spellings of one vocabulary**, related by a small set of systematic edge rewrites (prefix/suffix substitutions) that keep frequency rank and keep each word's context, or **two independent vocabularies** (separate tables) that only share a glyph inventory?

A frequency-level match alone cannot decide this: any two vocabularies built from the same glyphs let a few suffix swaps move frequent A words onto frequent B words. The deciding prediction of a rewrite is that a mapped pair (w in A, f(w) in B) is **the same item**: f(w) keeps w's neighbours (after the neighbours are mapped too) and w's line position, more than another B word of the same frequency and the same edge glyphs does.

Known before this file (disclosure). Running-text (`voynich_running`, 10b) A/B counts: chedy 1/491, shedy 2/422, qokeedy 0/307, otedy 0/140, chor 177/27, shor 69/26, cthy 94/6, cthol 52/3, daiin 498/306, ol 106/423, chol 275/100. Cell token counts (Currier, hand, section): A-1-herbal 8,029; A-1-pharmaceutical 2,339; A-1-text_only 215; A-3-stars 753 (2 pages); B-3-stars 10,429; B-2-biological 6,259; B-2-herbal 2,361; B-5-herbal 580; B-3-herbal 535; others smaller. The 197 A/B pages fall in 49 bifolium blocks (ZL `$Q`,`$B`; fRos has no header and is its own block): 28 all-A, 21 all-B, none mixed. Text sizes: Bede 73,444, Decameron 63,506, Dante 101,602 words. No coverage, rule, correlation or context statistic below has been computed.

## Data and units

- **Voynich**: `lib10.load_corpus("voynich_running", version="10b")`, tokens with `cu` in {A, B}. Units = 10b glyph units (`t["u"]`). Adjacency for neighbours: same line, `L.pair_mask(tokens, 1, "line")` (no `brk` crossed).
- **Blocks**: bifolium block = (ZL `$Q`, `$B`) of the page (`scripts42/common42.py::zl_headers`); fRos = block ("Ros", "0").
- **FIT / HELD-OUT split (by block)**: blocks are put in 4 strata (A-herbal, A-other, B-herbal, B-other; a block's stratum = its language and the section holding most of its tokens). Within each stratum the blocks are shuffled with `random.Random(75)` and the first ceil(n/2) go to FIT, the rest to HELD-OUT (HO). Every statistic named "held-out" uses HO pages only; rules are learned on FIT pages only.

## The mapping

**Rule.** r = (side, a, b), side in {prefix, suffix}, a = 1-3 units, b = 0-3 units, a != b. A rule applies to a word whose edge on that side equals a and that keeps at least 1 unit after a is removed; the edge a is replaced by b.

**Rule set R and the map f_R.** At most one prefix rule and one suffix rule act on a word: on each side the applicable rule with the longest a wins (tie: the earlier-learned rule). Prefix and suffix rewrites are applied together to the original word. Words with no applicable rule map to themselves.

**Objective: frequency-weighted coverage.** p_A, p_B = type distributions (token shares) of A and B on the pages in use. q_f(v) = sum of p_A(w) over A types w with f(w) = v. Coverage O(f) = sum over v of min(q_f(v), p_B(v)) (the overlap of the mapped A distribution with the B distribution; 1 = identical, identity map gives the raw A/B overlap). Frequent words weigh by their frequency, so the objective keeps frequency rank.

**Candidates.** From the top 300 FIT types of A and of B, every pair (w, v), w != v: each split where w and v share a stem of >= 1 unit at the start gives the suffix candidate (suffix, rest of w, rest of v); a shared stem at the end gives a prefix candidate; only candidates within the length limits are kept. Support = sum over generating pairs of min(p_A(w), p_B(v)). The 400 candidates with the highest support are kept.

**Learning (greedy, k fixed).** **k = 8.** Start with R empty (identity). At each step add the candidate that raises FIT coverage most; stop at k rules or when the best gain is below 0.0005. Deterministic (ties by candidate order: support, then string order).

## Statistics (all on HELD-OUT pages)

- **G (coverage gain)** = O_HO(f_R) - O_HO(identity). Also reported: R_closed = G / (1 - O_HO(identity)).
- **Delta-rho (rank-correlation gain)**: over the 200 most frequent A FIT types w, Spearman rho between the A-HO count of w and the B-HO count of f(w), minus the same rho with f = identity. Also reported: rho over changed pairs only (f(w) != w).
- **Mapped pairs for the context tests**: w among the 200 most frequent A FIT types, f(w) != w, A-HO count of w >= 5 and B-HO count of f(w) >= 5.
- **Partner pool** of a pair: B types v' != f(w) with B-HO count in [c/3, 3c] (c = B-HO count of f(w)), count >= 5, and the same first unit and the same last unit as f(w). If fewer than 3 such types: same last unit only; if still fewer than 3: any type in the count band. The tier used is reported. The pool holds frequency and edge glyphs fixed, so what remains is item identity.
- **C_nb (neighbour preservation)**. Neighbour profile of an A type w: counts of ("<", f(previous word)) and (">", f(next word)) over its HO occurrences (neighbours mapped through f); of a B type v: counts of ("<", previous) and (">", next) over B-HO occurrences. s(w, v) = cosine of the two count vectors. C_nb = mean over mapped pairs of [s(w, f(w)) - mean over pool v' of s(w, v')].
- **C_pos (position preservation)**. Position profile of a type over its HO occurrences: line-initial rate, line-final rate, mean relative line position (j / (n - 1), 0.5 for one-word lines). d = sum of absolute differences of the three. C_pos = mean over mapped pairs of [mean over pool d(w, v') - d(w, f(w))]. Positive = the mapped pair is closer in position than the partners.
- **Secondary (descriptive)**: hit lift H = token share of changed A-HO types (A-HO count >= 2) whose image is attested in B-HO, minus the share of the same types attested in B-HO unchanged; rule table (per rule: FIT gain, A types changed, top pairs with A/B counts); rule stability (Jaccard of the rule sets learned on FIT vs learned on HO; pooled vs herbal).

## Nulls (own and standard)

- **Label permutation by bifolium block (null for G and Delta-rho)**: the 49 blocks keep their FIT/HO assignment; the A/B labels are permuted across blocks (number of A blocks fixed), pages take their block's label, rules re-learned and G, Delta-rho recomputed. **100 seeds** (7800-7899). Expected to be passed easily if A and B differ at all; it tests only that the gain is more than label noise.
- **Partner null (C_nb, C_pos)**: for each pair, f(w) replaced by one random v' from its pool; 1,000 draws (seed 7500). z = (obs - mean)/sd, empirical p = (#null >= obs + 1)/(N + 1).
- **Within-page token shuffle (own-shuffle null for C_nb, C_pos; the standard shuffled-Voynich control)**: A and B tokens shuffled within each page (`L.shuffle_tokens(..., "within_page", seed)`), seeds 7900-7929 (30). Type counts per page are unchanged, so f is unchanged; neighbours and positions are destroyed. Mean, sd, z, ratio reported.

p-values for Holm are one-sided normal tails of z (100 or 30 seeds cannot reach Holm thresholds empirically); the empirical rank is reported next to each, and a test passes only if z-based Holm passes **and** obs exceeds every value of the corresponding seeded null.

## Tests and Holm family

Two strata: **pooled** (all A vs all B) and **herbal** (herbal A vs herbal B, the one cell that holds section fixed; hand cannot be held fixed there: herbal A is hand 1, herbal B hands 2, 3, 5).

- **P1**: G > label-permutation null.
- **P2**: Delta-rho > label-permutation null.
- **P3**: C_nb > partner null, and C_nb > within-page shuffle null (z >= 2 and above all 30 seeds).
- **P4**: C_pos > partner null, and C_pos > within-page shuffle null (same rule).

Holm over the 8 tests (P1-P4 x pooled, herbal), one-sided alpha 0.05; for P3 and P4 the Holm p is the partner-null p and the shuffle condition is an extra requirement.

**Hand-and-section-fixed cell (exploratory, no Holm)**: hand 3 stars A (753 tokens, 2 pages) vs hand 3 stars B. Too small to learn rules on; reported: G and C_nb of the pooled-FIT rules applied to this cell (all its pages), with the partner null.

## Controls (same code, same skeleton, same FIT/HO blocks)

Language controls are laid word by word onto the real Voynich A positions (text "A") and B positions (text "B") in reading order, keeping every token's page, line, block, section and position; only the word changes. Units are letters. Language texts on the Voynich skeleton have no natural line positions, so **C_pos has no language positive control; its positive control is PC-V**.

**Positive controls (must be recovered).** A rule is *recovered* if a learned rule has the same side and the same change in a context of at most 2 units (suffix: a' = c+a, b' = c+b; prefix: a' = a+c, b' = b+c).
- **PC-L, Latin orthography (Bede).** A = `load_full_text("latin_bede")` words from the start; B = words from offset 30,000 (disjoint), respelled medieval-style: L1 suffix ae -> e (words >= 3 letters); L2 prefix h -> nothing (words >= 3 letters); L3 internal ti -> ci before a vowel, not word-initial; L4 mihi -> michi, nihil -> nichil. L1, L2 are edge rules; L3, L4 are internal (not expressible; they only lower the ceiling). **Pass**: both L1 and L2 recovered, G > 0, P3 partner z >= 2 and above the shuffle null.
- **PC-I, respelled Italian (Decameron, `italian_prose`).** A from the start; B from offset 30,000, respelled: I4 every "gli" -> "li" (applied first); I1 suffix o -> u; I2 suffix are -> ar; I3 prefix ch -> c. **Pass**: at least 2 of I1-I3 recovered, G > 0, P3 as PC-L.
- **PC-V, cipher on the Voynich itself.** Currier A pages only: the A blocks are split in half within FIT and within HO (seed 7520) into A1 ("A") and A2 ("B"); A2 is rewritten: V1 suffix [o, r] -> [e, d, y]; V2 suffix [o, l] -> [e, e, y]; V3 prefix [ch] -> [qo, k]; V4 prefix [d] -> [t]. **Pass**: at least 3 of 4 recovered, G > 0, P3 and P4 partner z >= 2 and above the shuffle null.
- **PC-Vh (power for the herbal stratum)**: PC-V restricted to herbal A pages. Pass rule as PC-V; if it fails, a herbal-stratum fail is labelled "underpowered", not "no rewrite".

**Negative controls (must not pass the context tests).**
- **NC-U, unrelated texts**: English (`data/caesar_words.json`, the English translation, from word 1,000) on A positions vs Italian (Decameron) on B positions. **Pass**: P3 and P4 partner z < 2.
- **NC-T, Timm generator run twice**: `scripts23/sf23/nulls.py::timm_tokens(A tokens, 7600+s)` and `timm_tokens(B tokens, 7700+s)`, s = 0-29 (the generator starts from the first 60 real words of each side). **Pass**: P3 and P4 partner z < 2 in at least 80% of the 30 seed pairs. The Voynich C_nb z must also exceed the 95th percentile of the NC-T z values for a "rewrite" verdict.
- **Reference (no pass rule)**: NC-R related languages, Bede on A vs Dante on B; S-enc, Bede on A vs substitution-encrypted Bede (seed 1, from offset 30,000) on B (a whole-alphabet rewrite that edge rules cannot express).

The five standard controls enter as: Bede (PC-L, NC-R), Dante (NC-R), substitution-encrypted Latin (S-enc), Timm (NC-T), shuffled Voynich (the within-page shuffle null).

If a positive control fails or a negative control passes a context test, that context test is "not certified" and cannot carry a verdict.

## Verdict rules

- **REWRITE SUPPORTED** (one vocabulary, two spellings): controls valid; pooled P1, P2, P3 pass Holm; P4 passes if PC-V passed P4; herbal P3 passes (or PC-Vh failed, then reported as pooled-only); Voynich pooled C_nb z above the NC-T 95th percentile.
- **SEPARATE VOCABULARIES FAVORED**: controls valid; P3 and P4 fail in both strata (herbal only counts if PC-Vh passed). The frequency-level mapping (P1, P2, R_closed) is then reported as what two vocabularies over one glyph inventory allow, next to NC-T and NC-U.
- **FREQUENCY-LEVEL MAPPING ONLY**: P1/P2 pass, P3 passes in one stratum only, or passes but does not exceed NC-T.
- Anything else: **INCONCLUSIVE**, with the failing piece named.

## Outputs

`scripts75/common75.py` (data, rules, statistics), `scripts75/750_run.py` (all strata, controls, nulls; 3 worker processes, nice 10), `results75/ab_mapping.json`, report `scripts75/REPORT75_AB_MAPPING.md` (verdict first; controls; learned rules and top mapped pairs as glyph strings only; limits).
