> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 104 preregistration: could a Lavinde-type 1379 cipher, applied to Latin or Italian, produce Voynich-like text statistics?

Written and merged **before any round-104 generator has been run**. Known before writing (earlier rounds, corpus 10b, `voynich_running`): char-unit H2 2.607 (Voynich) against 3.475 (Bede) and 3.383 (Dante); mean word length 4.25 / 6.09 / 3.92; type/token 0.206 / 0.305 / 0.186. Nothing else has been computed. Deviations go in the report's "Deviations" section.

Scripts `scripts104/1040-1049_*`, library `scripts104/lib104.py`, results `results104/`, report `scripts104/REPORT104_LAVINDE_CIPHER.md`, figure `results104/metrics.png`.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Question

the project owner has paired several Voynich forms with signs from Gabriel de Lavinde's 1379 papal cipher keys (`data101/cipher_alphabets_1379_1450/`, from Meister 1906). Those keys use one sign per letter, bracketed variant signs for some letters (keys 6, 9, 15, 17), lists of nulls (5 to 9 per key), some multi-letter signs, and nomenclator code groups (keys 13, 26). Round 104 asks only about **text statistics**: if Bede (Latin) or Dante (Italian) were enciphered by such a system, can the result look like Voynich on the established metrics? Shape similarity of signs is round 100's question and is not tested here. No decipherment claim, no assigned meanings.

## Parameters taken from the real keys (verified against `data101/.../index.json` and its README)

- Null signs per key: 5 to 9 (counted: k23 9; k01, k08, k12, k22, k25, k27 6; k02, k05, k14 5; 60 in all). Generators use 6 null signs by default and 9 in a sensitivity cell.
- Variant (homophone) signs: Meister prints bracketed variants for q (key 6), n and r (key 9), y and z (keys 15, 17). Generator "lavinde" gives n and r one extra sign each (used with probability 0.5); q, y, z are too rare to matter.
- Nomenclator code groups of keys 13 and 26 are letter pairs (README). Generators use 2-sign groups, and 1-sign groups as an alternative.
- Multi-letter signs (con, et, ...) are taken from the round brief, not re-verified against the Meister scan in this round (the scan is not in the checkout). The null **rate** and the abbreviation and nomenclator **coverage** are not in the data101 record at all, so they are swept, not set.
- The 1401 Mantua (Simeone de Crema) vowel-heavy homophone practice is **reported** (Kahn; Meister 1902), not verified here (HathiTrust blocked in round 101).

## Generators (`scripts104/lib104.py`)

Applied to `latin_bede` and `italian_dante` of corpus 10b (identical 34,873-token length and the Voynich page and line skeleton). Word spaces are kept (modelling assumption; the real keys' use of spaces is not tested). Every output sign is a private-use character so `w` is unique per unit sequence.

- **A** simple substitution (one sign per letter; this is `lib10.substitution_encrypt`'s case: a bijection leaves every metric below unchanged, which is the baseline and a check).
- **B** A plus nulls, share of output symbols that are nulls r in {0.05, 0.10, 0.15, 0.20, 0.30}, mode uniform (between any symbols and at word edges, one null per gap with equal probability) or edge (only at word start or end, geometric count).
- **C** A plus homophones: `lavinde` (n, r: 2 signs), `vowel2`, `vowel3`, `vowel4` (each of a e i o u gets k signs), `flat40`, `flat60` (total sign count 40 or 60 allotted by letter frequency). A variant is chosen uniformly.
- **D** A plus abbreviation signs, level 1 (con initial, et whole word, us final), 2 (adds um, bus, que final, per, pro initial, rum final), 3 (adds more endings), greedy longest match.
- **E** A plus nomenclator: the most frequent words up to token coverage c in {0.10, 0.20, 0.30, 0.40} replaced by a fixed code group of length 1 or 2 signs (2: pairs of alphabet signs), plus variants c = 0.20 and 0.40 with 3 groups per word, length 2.
- **F** 24 combinations drawn by a seeded Latin-hypercube-like sampler over the parameter ranges of B, C, D, E (all four components independently on or off).

At least **30 seeds** per setting (seed = cipher key and all random choices).

## Metric panel (17 scalars, all on the output as units; library functions imported)

`lib10`: H1, H2, H3 (char/sign entropies), mean word length, type/token ratio, hapax share, `one_edit_adjacent_rate`, `adjacent_identical_rate`, `repeated_bigram_share` (the daiin daiin repetition structure). Derived from `lib10` word-length distribution: SD of word length, share of words of length at most 2, share of length at least 8. Zipf slope (log-log OLS over ranks 1-200; new helper, no earlier definition). Positional glyph structure: first-unit entropy, last-unit entropy, and round-79 `edge` lock-in (`scripts79/791_profile.edge`, imported). Line-level closure: round-70 glyph carry-over (`scripts70/701_edge_stripped.mi_int`) of last unit to next first unit, over line breaks divided by a size-matched within-line sample (5 draws): about 1 for running prose, near 0 for Voynich (round 70; 97). A cipher on the pseudo-line skeleton cannot create closure, so this metric is expected not to move; it is reported, not tuned.

## Scale and distance

- **s_m (scale)**: Voynich own-half spread, the SD over 30 random page-halves (complementary halves A, B, seeds 104100 to 104129) of m(A) minus m(B). Conservative; the N bias cancels.
- **z per metric**: (mean over seeds of setting minus the Voynich full-corpus value) / s_m. Also the plain z over seeds is reported (setting mean minus Voynich over the SD across seeds), which is huge when seeds hardly vary and is not used for ranking.
- **Overall distance D**: root mean square of min(|z_m|, 10) over the 17 metrics (clipping avoids one saturated metric dominating). Median unclipped |z| also reported. Reference points: Voynich own-half D (30 splits), Bede, Dante, encrypted Bede (substitution_encrypt seed 1), shuffled Voynich (within_page, seed 20261117), the Timm-style fake if loadable (otherwise stated).
- **Permutation null** (best setting per family and the controls): 30 paired runs; for split i the same half of pages is cut from the Voynich and from the setting (seed i); statistic D of the mean paired difference; null by random sign flips of the 30 paired differences (5,000 draws); p is the share of null D at least the observed D. A small p says the setting is distinguishable from Voynich.

## Positive control (method validity)

Hidden texts are made with known settings that are **not** grid points and use held-out seeds (9001 and up): for each of A, B, C, D, E, two hidden settings (B: edge 0.13 and uniform 0.22; C: vowel3 plus n r, flat50; D: level 2 and level 3; E: c 0.25 length 2 and c 0.15 length 1) with 2 seeds each = 20 texts from Bede, and the same 20 specifications applied to Caesar (cross-text). Blind fit: each hidden text's metric vector is matched to the grid (all families incl. F) by standardised Euclidean distance (standardised by the grid-wide SD of each metric), and the family of the nearest setting is the call. **Gate:** family correct for at least 80% of same-source hidden texts, and no confusion between B, C and E in more than 15% of the texts of any one of them. Cross-text recovery is reported, not gated. If the gate fails, the verdict is "inconclusive (instrument)".

## Verdict rules (set now)

- Metrics J = {H2, H3, mean word length, SD word length, type/token, hapax}. A setting **reaches the low-entropy-plus-word-structure target** if all six are within 3 s_m of Voynich at once. It **reaches the full panel** if all 17 are within 3 s_m.
- Verdict "Yes, a Lavinde-type cipher can produce Voynich-like statistics": some setting reaches the full panel with permutation p above 0.05.
- "Partly": some setting reaches the J target but not the full panel (closure, repetition, or edge structure missing).
- "No": no setting reaches J.
- All three are conditional on the positive-control gate. Tables list which metrics move toward Voynich (|z| smaller than for A on the same text) and away, per family.
- Also stated: the direction of each mechanism on H2 (homophones and nulls expected to raise it; abbreviation and nomenclator to lower it or shorten words), and whether any setting reaches Voynich's low H2 and its word structure together.

## Limits stated in advance

Statistics only; shape similarity belongs to round 100. The cipher families are the ones the project owner's brief and the data101 record support; real null rates and nomenclator coverage are unknown and swept. Abbreviation lists are illustrative. A no here does not say Voynich is not enciphered, only that these generator families on these two texts do not reproduce this panel. Sources Latin and Italian only.
