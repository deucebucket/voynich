# Round 75: Currier A/B rewrite mapping (refs #43, #188)

Preregistered in `scripts75/PREREG75_AB_MAPPING.md` (PR #312, merged before any number was computed). Code `scripts75/common75.py`, `scripts75/750_run.py`; numbers `results75/ab_mapping.json` (runtime 181 s, 3 processes, nice 10). Suggested by an outside audit (`docs/review/gemini_audit_2026-11-21.html`).

No decipherment is claimed and no meanings are assigned. Words are glyph strings (units joined by "."). Results are numbers against controls.

## Verdict

**SEPARATE VOCABULARIES FAVORED (preregistered rule: the context tests P3 and P4 fail in both strata, and every control is valid).**

Eight edge rules learned on FIT bifolia do move frequency mass from A onto B: held-out coverage rises from 0.332 to 0.427 (G +0.095, z 6.5 against 100 bifolium label permutations). This is the "chol / chedy" kind of link the audit pointed at: the top rule is -o.l -> -e.d.y (ch.o.l -> ch.e.d.y, sh.o.l -> sh.e.d.y). It does not behave like a rewrite of one vocabulary, though:

- **Rank is not preserved.** The mapped pairs agree on held-out frequency rank no better than leaving A words unchanged: Delta-rho -0.011 (label null mean -0.063, sd 0.057, z 0.90; herbal -0.088, z -0.49). The positive controls gain +0.11 to +0.41.
- **Neighbours are not preserved beyond page co-location.** Pooled C_nb beats the frequency- and edge-matched partner null (z 2.50, Holm p 0.0062 < 0.0083), but the within-page shuffle, which destroys adjacency and keeps page vocabularies, produces almost the same value (shuffle mean 0.0081 vs observed 0.0159, z 1.25, below the shuffle maximum 0.0196). So the partner-null excess comes from which pages the words occur on, not from what stands next to them. Herbal (section held fixed): C_nb -0.005, partner z -0.61.
- **Line position is not preserved**: C_pos partner z 1.56 pooled, 1.21 herbal.
- **The rules are not stable.** Rules learned on HO bifolia share 4 of 12 distinct rules with the FIT set (Jaccard 0.33 pooled; 0.07 herbal), and pooled vs herbal 0.23.

The planted rewrites in the controls are recovered exactly. They keep neighbours (partner z 4.3 to 12.5, shuffle z 3.1 to 22) and, in the Voynich-on-Voynich cipher, line position too (z 2.9 / 3.7). Herbal power is adequate (PC-Vh passes). The negative controls do not pass. In plain words: the A to B edge swaps are what two vocabularies over one glyph inventory allow. Unrelated English vs Italian on the same skeleton closes 12% of its gap, Voynich 14%. A mapped A word and its B image do not act as the same item.

## Data, split, audit numbers re-measured

`voynich_running` 10b, Currier A 11,336 tokens, B 23,184. 49 bifolium blocks (28 A, 21 B, none mixed; fRos its own block), split per stratum (seed 75): A FIT 5,911 / HO 5,425, B FIT 12,859 / HO 10,325; herbal A 4,030 / 3,999, herbal B 1,922 / 1,554.

The audit's counts (every locus, `voynich_all`), A / B: chedy 1 / 496, shedy 2 / 425, qokeedy 0 / 307. All three match the audit. otedy 0 / 160, chor 179 / 27, shor 69 / 27, cthy 94 / 6, cthol 52 / 3. Running text: chedy 1 / 491, shedy 2 / 422, otedy 0 / 140, chor 177 / 27.

## Controls

| Control | Planted edge rules recovered | G (HO) | R_closed | Delta-rho | C_nb partner z | C_nb shuffle z | C_pos partner z | C_pos shuffle z | Pass |
|---|---|---|---|---|---|---|---|---|---|
| PC-L Latin classical vs medieval spelling (Bede) | 2 / 2 (-a.e -> -e, h- -> 0-) | +0.022 | 0.035 | +0.106 | 4.33 | 3.07 (above all 30) | 1.38 | 0.97 | yes (C_pos has no language PC, as preregistered) |
| PC-I Tuscan vs respelled Italian (Decameron) | 2 / 3 (-o -> -u, c.h- -> c-; -a.r.e -> -a.r missed) | +0.131 | 0.239 | +0.197 | 12.48 | 22.2 (above all) | 0.80 | 0.08 | yes |
| PC-V cipher on Currier A (4 fixed edge substitutions) | 4 / 4 | +0.281 | 0.377 | +0.412 | 5.01 | 4.49 (above all) | 2.91 | 4.18 (above all) | yes |
| PC-Vh same, herbal A only (herbal power) | 4 / 4 | +0.237 | 0.314 | +0.395 | 4.29 | 3.80 (above all) | 3.70 | 3.85 (above all) | yes |
| NC-U English vs Italian (unrelated) | - | +0.117 | 0.121 | +0.222 | -1.66 | -3.25 | 0.85 | 0.19 | yes (no context pass) |
| NC-T Timm generator twice, 30 seed pairs | - | mean +0.007 (max 0.028) | mean 0.008 | mean -0.056 | mean 0.45, 95th pct 1.99, 93% < 2 | - | mean 0.08, 100% < 2 | - | yes |
| NC-R Bede vs Dante (related languages, reference) | - | +0.100 | 0.109 | +0.058 | 1.20 | - | 1.10 | - | reference |
| S-enc Bede vs substitution-encrypted Bede (reference) | - | +0.066 | 0.066 | +0.272 | 3.83 | - | -0.39 | - | reference |

Planted rules. PC-L: L1 -ae -> -e, L2 h- -> nothing, plus internal ti -> ci before a vowel and mihi/nihil -> michi/nichil, which no edge rule can express. PC-I: gli -> li, -o -> -u, -are -> -ar, ch- -> c-. PC-V: -o.r -> -e.d.y, -o.l -> -e.e.y, ch- -> qo.k-, d- -> t-.

Notes on the controls:
- NC-T is weak. Two Timm runs share almost no frequent vocabulary, so only 4.0 mapped pairs per seed reach the count floor on average, and 4 of 30 seeds have none (their z is undefined and was counted as "< 2"; the 95th percentile is over the 26 others).
- S-enc keeps neighbours (z 3.8) through a handful of pairs: the same Latin seen through a partial letter map is still the same text. It is reference only.
- The pooled Voynich result shows that the partner null alone is not enough. Shuffled Voynich gives partner-null C_nb values near +0.008 (about 1.3 partner sd) because mapped pairs share pages and sections. The preregistered shuffle condition is what separates this from a context signal.

## Voynich results

| Stratum | O_HO identity -> mapped | G (label z) | R_closed | Delta-rho (label z) | rho changed pairs | hit lift | Mapped pairs | C_nb obs, partner z, shuffle z | C_pos obs, partner z, shuffle z |
|---|---|---|---|---|---|---|---|---|---|
| pooled | 0.332 -> 0.427 | +0.095 (6.53, above all 100) | 0.142 | -0.011 (0.90) | 0.40 | +0.118 | 53 | 0.0159, 2.50, 1.25 | 0.0431, 1.56, 2.07 |
| herbal A vs herbal B | 0.283 -> 0.369 | +0.087 (3.83, above all) | 0.121 | -0.088 (-0.49) | 0.35 | +0.152 | 23 | -0.0052, -0.61, -0.77 | 0.0382, 1.21, 0.64 |

Label-permutation null: G mean -0.014 (sd 0.017) pooled, -0.025 (sd 0.029) herbal. On permuted labels, 3.2 rules on average pass the gain floor pooled and 7.3 herbal.

**Holm over 8** (one-sided normal p of z; a test passes only if Holm rejects and the extra condition holds):

| Test | p | Holm threshold | Holm rejects | Extra condition | Pass |
|---|---|---|---|---|---|
| P1 pooled (G) | 3.4e-11 | 0.0063 | yes | above all 100 | **yes** |
| P1 herbal (G) | 6.3e-05 | 0.0071 | yes | above all 100 | **yes** |
| P3 pooled (C_nb) | 0.0062 | 0.0083 | yes | shuffle z 1.25, not above all | no |
| P4 pooled (C_pos) | 0.059 | 0.010 | no | shuffle z 2.07, above all | no |
| P4 herbal (C_pos) | 0.114 | 0.0125 | no | no | no |
| P2 pooled (Delta-rho) | 0.18 | 0.017 | no | no | no |
| P2 herbal (Delta-rho) | 0.69 | 0.025 | no | no | no |
| P3 herbal (C_nb) | 0.73 | 0.05 | no | no | no |

**Hand and section fixed (exploratory)**: hand 3 stars A (753 tokens, 2 pages) vs hand 3 stars B, using the pooled-FIT rules: G +0.019, R_closed 0.026, Delta-rho -0.031, 3 mapped pairs, C_nb partner z 0.54, C_pos z 0.84. Too small to say anything.

### Learned rules (pooled, FIT, in order) with their largest A types

The counts are A / B over all A/B running text. "B count of A word" shows that most A sources also occur in B unchanged.

| # | Rule | FIT gain | A types changed (FIT) | Example: A word -> image (A count; B count of image; B count of A word) |
|---|---|---|---|---|
| 1 | -o.l -> -e.d.y | 0.0437 | 150 | ch.o.l -> ch.e.d.y (275; 491; 100), sh.o.l -> sh.e.d.y (117; 422; 57), ch.e.o.l -> ch.e.e.d.y (66; 54; 98) |
| 2 | -o.r -> -o.l | 0.0114 | 138 | ch.o.r -> ch.o.l (177; 100; 27), sh.o.r -> sh.o.l (69; 57; 26), ch.e.o.r -> ch.e.o.l (50; 98; 30) |
| 3 | -o -> -e.y | 0.0100 | 108 | sh.o -> sh.e.y (103; 201; 14), ch.o -> ch.e.y (57; 247; 16) |
| 4 | cth- -> qo.k- | 0.0089 | 42 | cth.y -> qo.k.y (94; 112; 6), cth.e.y -> qo.k.e.y (37; 89; 11), cth.a.r -> qo.k.a.r (14; 141; 3) |
| 5 | ch.a- -> a- | 0.0080 | 17 | ch.a.i.i.n -> a.i.i.n (38; 368; 10), ch.a.r -> a.r (33; 265; 43) |
| 6 | -tch.y -> -l | 0.0066 | 14 | qo.tch.y -> qo.l (49; 136; 13), o.tch.y -> o.l (30; 423; 12) |
| 7 | ch.o- -> o- | 0.0061 | 151 | ch.o.d.y -> o.d.y (43; 28; 43), ch.o.k.y -> o.k.y (27; 49; 7) |
| 8 | -ch.y -> -a.i.n | 0.0073 | 47 | qo.k.ch.y -> qo.k.a.i.n (40; 275; 26), k.ch.y -> k.a.i.n (30; 42; 4) |

FIT coverage 0.349 -> 0.451. Rules re-learned on HO bifolia: -o -> -d.y, -o.l -> -e.d.y, -o.r -> -o.l, -tch.y -> -k.a.r, ch.a- -> a-, ckh- -> qo.k.e-, cth- -> qo.k-, d.o- -> a-. Herbal FIT rules: -o.l -> -e.d.y, -o.r -> -d.y, ch.a- -> a-, -ch.y -> -a.r, -o -> -o.l, ch.o- -> o-, cth- -> ch.e.k-, o.tch- -> o.k.e-. Rules 1, 4 (in a varying form) and 5 recur. The rest change with the split.

### Top mapped pairs (pooled, HO counts)

Columns: A word -> B image; A-HO count; B-HO count of image; B-HO count of the A word itself; A-HO count of the image; neighbour cosine pair / partner mean; position distance pair / partner mean.

| A -> B | nA | nB | A word in B | image in A | s_nb pair / pool | d_pos pair / pool |
|---|---|---|---|---|---|---|
| ch.o.l -> ch.e.d.y | 125 | 246 | 55 | 0 | 0.254 / 0.257 | 0.187 / 0.076 |
| ch.o.r -> ch.o.l | 74 | 55 | 10 | 125 | 0.220 / 0.208 | 0.104 / 0.258 |
| sh.o -> sh.e.y | 60 | 66 | 8 | 40 | 0.174 / 0.131 | 0.406 / 0.385 |
| sh.o.l -> sh.e.d.y | 47 | 172 | 24 | 0 | 0.235 / 0.190 | 0.118 / 0.195 |
| cth.y -> qo.k.y | 47 | 51 | 1 | 13 | 0.263 / 0.141 | 0.051 / 0.307 |
| ch.e.o.l -> ch.e.e.d.y | 43 | 33 | 57 | 1 | 0.114 / 0.122 | 0.097 / 0.127 |
| sh.o.r -> sh.o.l | 32 | 24 | 9 | 47 | 0.045 / 0.079 | 0.208 / 0.448 |
| o.k.e.o.l -> o.k.e.e.d.y | 30 | 55 | 14 | 2 | 0.280 / 0.155 | 0.055 / 0.183 |
| ch.e.o.r -> ch.e.o.l | 28 | 57 | 17 | 43 | 0.124 / 0.135 | 0.203 / 0.260 |
| cth.o.l -> cth.e.d.y | 27 | 6 | 0 | 1 | 0.123 / 0.058 | 0.415 / 0.367 |
| qo.tch.y -> qo.l | 26 | 57 | 8 | 2 | 0.119 / 0.078 | 0.149 / 0.171 |
| cth.e.y -> qo.k.e.y | 26 | 46 | 4 | 14 | 0.112 / 0.064 | 0.163 / 0.179 |

The headline pair ch.o.l -> ch.e.d.y is the clearest case. Its neighbour similarity equals the partners' (0.254 vs 0.257), it is further apart in line position than they are (0.187 vs 0.076), and ch.o.l itself occurs 55 times in B HO. Rule 2 also maps A words onto other A words: ch.o.r -> ch.o.l, and ch.o.l occurs 125 times in A HO.

## Limits

- **Rule family.** At most 8 edge rules of up to 3 units. Internal changes and lexically diffuse change (a rule that hits some words and not others) are not modelled. PC-L shows that a text with internal changes is still recovered, but a real dialect boundary could be more irregular than any control here.
- **Context tests rest on few pairs**: 53 pooled, 23 herbal, with at least 5 HO tokens on each side. Herbal power was checked with PC-Vh (passed), but the planted rewrite there is clean and complete.
- **Hand and language cannot be separated.** A is almost entirely hand 1, so A vs B is also hand 1 vs hands 2, 3 and 5. The one cell that holds hand and section fixed (hand 3 stars) has 753 A tokens and gives 3 pairs.
- **Language controls have no line positions on the Voynich skeleton**, so C_pos is certified only by PC-V and PC-Vh.
- **NC-T yields few pairs** (4 per seed; 4 seeds with none).
- **A one-to-one bijection was not imposed.** Many A types may map to one B type, as the audit's "bijection" wording would forbid. That makes the test easier to pass, and it still fails.
- **"Separate vocabularies favored" is a verdict about edge rewrites that keep context.** It does not rule out a relation between A and B through some other mechanism, for example a shared generator with different settings.

## Deviations

1. Prefix and suffix on one word: the suffix rule is applied, and the prefix rule only if at least one stem unit remains (the prereg said "applied together" without fixing the overlap case).
2. For the herbal stratum, the label permutation permutes labels among the 32 blocks that hold herbal pages, not all 49.
3. NC-T seeds with no eligible pair (4 of 30) were counted as "z < 2". The 95th percentile is over the 26 defined values.
4. The within-page shuffle evaluations used 200 partner draws per seed. Only the observed C values enter the shuffle null, and those do not depend on the draws.
5. In the hand-3 cell output, `n_tokens.A_fit` reports the cell's A total (753) because the cell has no FIT/HO split. This is cosmetic.
