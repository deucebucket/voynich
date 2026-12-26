# Round 51: line-initial words, the line break, and twins as a copying process

Preregistration: `scripts51/PREREG51_LINE_START_TWINS.md` (PR #237, merged before any measurement). Code: `scripts51/` (`common51.py`, `sim51.py`, `511_lineinit.py`, `512_run.py`, `513_twins.py`, `514_score.py`, `515_alternation.py`). Outputs: `results51/` (`partA.json`, `twins.json`, `alternation.json`, `fingerprints.jsonl`, `splits.jsonl`, `scores.json`, `tables.md`, logs). Refs #155, #188, #240. Follows rounds 37 and 47.

No decipherment is claimed and no meanings are assigned. "Reproduces" means a simulator's mean lands within 2 combined sd of the Voynich value (round-37 rule). It does not mean the manuscript was made that way.

## Verdict

1. **The enriched line-initial words are ordinary words with one unit added in front, by the preregistered rule ("prefix added to ordinary words").** On lines that are not paragraph-first, 20 word types are enriched at the line start (round-19 rule; 0 false flags in shuffles; the all-lines count is 17, equal to round 37's M11). 17 of the 20 are a single unit s, d, t, o or sh in front of a very common line-middle word: s+aiin, s+ain, s+air, s+ar, s+or, s+ol, d+aiin, d+ain, d+air, d+ar, d+or, d+shedy, t+ol, t+or, t+ar, o+aiin, sh+o. Two more are dch/tch + edy (dchedy, tchedy), and the last is the bare word y. The bare stems themselves are *depleted* at the line start: aiin 0 against 39 expected, ar 2 against 29, chedy 6 against 44, shedy 7 against 39, dy 2 against 25. The token-level tests agree. A line-first word with its first unit removed leaves a word that is attested at least twice in line-middle position 78.9% of the time, against 72.3% under within-line permutation (PSTRIP z +9.0; the length-matched expectation is 69.6%). The remainder also occurs elsewhere on the same line more often than chance (PLINE 5.7% against 3.1%, z +9.4). Line-first types missing from mid-line are also in excess (VNEW 26.5% against 15.2%, z +19.3), but every text that has real line breaks shows that too (Portuguese, German, Latin and Italian, z +6 to +49), and so does the SIGN prefix control (49.6% against 19.5%). So VNEW does not separate the two hypotheses, and the "both" rule is not met. One control is marginal: the within-page shuffled Voynich gives PSTRIP z +2.04, just over the preregistered |z| < 2 (see Controls).
2. **The pattern is concentrated in Currier B.** 17 of the 20 types are found in Currier B (hand 2: 10 types; hand 3: 7; stars section: 8). Currier A and hand 1 have only 2 (dchor, sho). In B the first-unit ratios (line-first share over line-middle share) are p 23, dch 23, tch 8.6, s 9.4 and pch 7.3. In A they are 2.1, 5.3, 2.0, 1.5 and 0.9. The prefix test is positive in every large stratum (PSTRIP z +3.7 to +6.8), A included.
3. **No carry-over across the line break; the break is a full reset.** The previous line's last word does not predict the next line's first glyph (C1 mutual information 0.0641 against 0.0641, z +0.0). Edge words do not join into attested words (C2 1.22% against 1.18%, z +0.2), and the next line does not copy the previous line's last word beyond the within-page null after Holm (C3 2.56% against 2.06%, z +2.2, Holm p 0.10). The hyphenation controls are detected strongly (simulated hyphenating scribe C2 z +93; the 1563 Portuguese print with its hyphens removed z +19; the 1485 German Herbarium, whose splits are unmarked, z +4.8). **Inside a Voynich line, the end of one word predicts the start of the next very strongly (C1 z +160). Across the break the dependence is exactly zero.** Every natural text has dependence across its line breaks: z +6.6 for Bede and +29.9 for Dante on the Voynich line skeleton, and +4.4 to +42 for the four texts with real line breaks. The Voynich line behaves as a closed unit.
4. **The twins do not look like copying with a first-glyph mutation.** qo/o and ch/sh twins sit only slightly closer than chance: 24.8% of twin tokens have an earlier twin within one line, against 21.4% in within-page shuffles (ratio 1.16, z +6.2). Identical repeats cluster about as much (1.17). Every self-citation simulator clusters twins far more (ratio 1.38 to 1.72). The twins also have **no direction**. The later member of a close pair is the rarer form 47.5% of the time (null 47.5%). In qo/o pairs the earlier member is the o-form 49.9% of the time (null 50.9%). The first form on a page is the commoner one 54.9% of the time (null 56.8%). The grille+self-citation simulators all show a copy direction (later form rarer, z +3.9 to +8.2; first form commoner, z +4.4 to +11). The twin rate does depend on line position. A word is a twin of a word in the previous 3 lines less often at the line start (4.0% against 6.3% null) and at the line end (3.6% against 7.9%), and more often in mid-line (9.9% against 7.8%). The first-minus-middle difference has z -8.0.
5. **Part B4: no variant reproduces M11, M12, M13 and M22 together.** **M11 is reproduced for the first time**, by the three line-start-vocabulary variants (LSV: gsc_LSV_LE_TM 16.8, gsc_LSV_LE_TM4 16.2, sc_k3_LSV_LE_TM 18.7, against 17). The two prefix variants do not reproduce it (LSP 0.2, LSX 1.1 to 2.3). **M13 is reproduced** by six variants with the first-glyph twin mutation (best 0.245 to 0.248 against 0.252). Round 47's best was 0.204. M12 is still short (best 0.465 against 0.535, z 3.0). M22 now undershoots (0.037 to 0.041 against 0.065, z 4 to 7) because the fixed 0.17 end-marker rate is too low; round 47's rule overshot at 0.15 to 0.67. The best round-51 setting is **gsc_LSV_LE_TM4: 7 of 23**, with 2 of the focal 4 (M11, M13), 3 of 4 line metrics X1-X4, D 5.79 and 15b distance 1.74. That is fewer outright than round 47's grille_cell_EO (12 of 23). A tension remains: the real line-start words are built as prefix + common word, yet only a fixed line-start vocabulary reproduces their concentration on a few types. Prefixing a locally common word (LSX) spreads them over too many types.
6. **D1 (deviation, #240): consecutive lines avoid starting with the same glyph. This is confirmed formally, and the line-start prefixes do not explain it.** Pairs of consecutive non-paragraph-first lines share their first unit 7.7% of the time, against 14.8% under the within-page line-order null (z -11.2, p 0.0005, 2,000 permutations). With paragraph starts included it is 6.1% against 11.9% (z -12.4), which matches round 50's figure. At lag 2 the same first unit is *more* common than chance (17.3% against 15.0%, z +3.6). Lags 3 and 4 are at chance. That is an alternating pattern. The effect holds:
   - in every large stratum, strongest in Currier A, hand 1 and herbal (4.7% against 13.7%, z -9.5);
   - when lines starting with a line-initial-excess unit (p pch dch tch t s y d) are removed (6.9% against 27.3%, z -12.3);
   - when the 20 enriched types are removed (7.0% against 15.9%, z -11.1).

   It is specific to the first glyph. The unit after it shows no avoidance (z -1.5). Second words and last glyphs show none either (z +2.9 and +0.2). The ALT positive control is detected (z -8.7). Bede, Dante, encrypted Bede, the Portuguese, German and Italian line-broken texts and the shuffled Voynich are all null (|z| ≤ 1.4). Pliny's edition lines give z +2.3 and the Timm fake z +5.1, both in the opposite direction (repetition).

## Part A: line-initial words

Eligible line: paragraph text, at least 3 words, first token not paragraph-initial, no `@` unit in the first word (3,305 lines). Line-middle = positions 2 to n-1.

### A1 enriched line-initial types (Voynich, eligible lines)

Round-19 rule: n ≥ 20, observed ≥ 1.5 × page-local expectation, z ≥ 4.5. "Remainder mid" = how often the word minus its first unit occurs in line-middle position.

| word | first unit + remainder | remainder mid | word mid | word line-first | O/E | z |
|---|---|---|---|---|---|---|
| dshedy | d + shedy | 306 | 0 | 29 | 9.18 | 15.3 |
| saiin | s + aiin | 344 | 51 | 54 | 4.65 | 13.2 |
| sain | s + ain | 87 | 21 | 34 | 5.72 | 12.1 |
| sor | s + or | 276 | 16 | 30 | 5.71 | 11.5 |
| sol | s + ol | 408 | 23 | 35 | 5.11 | 11.5 |
| dchedy | dch + edy | 0 | 6 | 17 | 7.17 | 10.0 |
| sar | s + ar | 250 | 24 | 30 | 4.59 | 9.7 |
| daiin | d + aiin | 344 | 458 | 155 | 1.83 | 8.3 |
| y | y | - | 141 | 62 | 2.52 | 8.0 |
| tol | t + ol | 408 | 14 | 19 | 4.23 | 7.3 |
| tchedy | tch + edy | 0 | 7 | 15 | 4.71 | 7.0 |
| sair | s + air | 47 | 10 | 12 | 5.45 | 6.9 |
| dair | d + air | 47 | 44 | 25 | 3.01 | 6.1 |
| dain | d + ain | 87 | 121 | 47 | 2.25 | 6.1 |
| sho | sh + o | 107 | 67 | 31 | 2.34 | 5.2 |
| tor | t + or | 276 | 9 | 9 | 4.28 | 5.0 |
| tar | t + ar | 250 | 20 | 13 | 3.43 | 5.0 |
| oaiin | o + aiin | 344 | 9 | 10 | 3.92 | 5.0 |
| dchor | dch + or | 276 | 10 | 11 | 3.67 | 5.0 |
| dor | d + or | 276 | 36 | 19 | 2.66 | 4.7 |

Depleted at the line start: aiin (0 against 39.2 expected), chedy (6 / 43.6), shedy (7 / 39.0), ar (2 / 28.9), dy (2 / 25.2), chey (5 / 30.5).

Controls (all lines / eligible lines): shuffled 0/0, Timm 0/0, Bede 0/0, Dante 0/0, encrypted Bede 0/0, Portuguese print 2/0, Herbarium 0/0, Pliny edition 14/13 (long Latin words such as *longitudinem*, *postremo*: the edition's line starts), Della Pittura 1/0, HYP 3/3 (word endings *um*, *us*, *is* carried to the next line), SIGN 2/2, LEX 15/15. **A line-start sign added to random words (SIGN) does not create enriched types. A fixed line-start vocabulary (LEX) does.**

### A1 by stratum (eligible lines)

| stratum | lines | enriched types | examples | PSTRIP z | first-unit ratio p / dch / tch / s / y |
|---|---|---|---|---|---|
| Currier A | 1,277 | 2 | dchor, sho | +4.3 | 2.1 / 5.3 / 2.0 / 1.5 / 3.7 |
| Currier B | 1,970 | 17 | saiin, dshedy, daiin, sain, sor, sol, sar, y | +6.8 | 23.0 / 23.2 / 8.6 / 9.4 / 5.7 |
| hand 1 | 1,204 | 2 | sho, dchor | +4.9 | 1.3 / 5.1 / 1.6 / 1.5 / 3.8 |
| hand 2 | 1,044 | 10 | dshedy, sol, sor, saiin, tchedy, sar, sain, pchedy | +4.3 | 55.6 / 20.9 / 10.2 / 7.0 / 3.9 |
| hand 3 | 887 | 7 | saiin, daiin, sain, sar, y, dain, dair | +6.2 | 7.7 / 58.0 / 9.8 / 15.5 / 8.5 |
| hand 4 / 5 | 60 / 78 | 0 / 0 | | +2.1 / +0.9 | |
| herbal | 1,317 | 3 | sho, dchor, qotchy | +3.8 | 10.3 / 5.1 / 2.7 / 1.6 / 3.2 |
| stars | 867 | 8 | saiin, daiin, sain, y, sar, dain, dair, dar | +6.1 | 6.5 / 44.3 / 8.6 / 15.4 / 9.7 |
| biological | 640 | 4 | sol, sar, saiin, y | +5.4 | 59.2 / 11.8 / 8.6 / 8.2 / 5.9 |
| pharmaceutical | 178 | 0 | | +4.5 | - / - / 8.4 / 2.0 / 6.7 |
| other | 303 | 1 | daiin | +3.7 | 27.7 / 27.7 / 3.9 / 6.1 / 3.1 |

Stratum permutation nulls use 300 permutations. Small strata have less power for enrichment (n ≥ 20 per type).

### A2 prefix vs vocabulary

Values are observed / within-line permutation null mean (z), 1,000 permutations. len = line-first / line-middle mean word length.

| corpus | VNEW | PSTRIP | PLINE | len |
|---|---|---|---|---|
| **Voynich** | 0.265 / 0.152 (+19.3) | **0.789 / 0.723 (+9.0)** | 0.057 / 0.031 (+9.4) | 1.081 |
| shuffled Voynich | 0.165 / 0.166 (-0.3) | 0.727 / 0.711 (+2.0) | 0.023 / 0.022 (+0.1) | 0.992 |
| Timm fake | 0.535 / 0.523 (+1.6) | 0.219 / 0.228 (-1.5) | 0.021 / 0.024 (-1.2) | 1.006 |
| Bede | 0.244 / 0.245 (-0.1) | 0.042 / 0.046 (-0.9) | 0.000 / 0.000 (-0.1) | 0.994 |
| Dante | 0.142 / 0.143 (-0.2) | 0.311 / 0.310 (+0.1) | 0.020 / 0.023 (-1.1) | 0.990 |
| encrypted Bede | 0.244 / 0.245 (-0.1) | 0.042 / 0.046 (-0.9) | 0.000 / 0.000 (-0.1) | 0.994 |
| Portuguese print (1563) | 0.368 / 0.216 (+8.1) | 0.156 / 0.187 (-1.6) | 0.037 / 0.050 (-1.2) | 1.103 |
| German Herbarium (1485) | 0.214 / 0.160 (+6.1) | 0.066 / 0.087 (-3.1) | 0.002 / 0.004 (-1.2) | 1.213 |
| Pliny (edition lines) | 0.174 / 0.112 (+49.2) | 0.098 / 0.149 (-10.0) | 0.001 / 0.001 (-2.3) | 1.223 |
| Della Pittura (edition lines) | 0.195 / 0.143 (+7.0) | 0.105 / 0.161 (-6.3) | 0.010 / 0.013 (-1.2) | 1.288 |
| HYP (hyphenating scribe) | 0.417 / 0.286 (+22.8) | 0.050 / 0.096 (-5.8) | 0.001 / 0.000 (+1.7) | 1.120 |
| SIGN (line-start sign, +) | 0.496 / 0.195 (+46.0) | 0.750 / 0.713 (+4.5) | 0.040 / 0.023 (+6.8) | 1.112 |
| LEX (line-start vocabulary, +) | 0.264 / 0.162 (+16.8) | 0.676 / 0.700 (-2.9) | 0.021 / 0.021 (-0.2) | 0.960 |

- Wrapping makes line-first words longer and rarer in every real text, so VNEW rises and PSTRIP falls there. Voynich line-first words are also longer (1.081), yet PSTRIP *rises*, against the length effect. The length-matched expectation is 0.696, below the null mean 0.723 and the observed 0.789.
- Per first unit, PSTRIP at the line start against line-middle: p 0.88 / 0.67 (n 24), t 0.75 / 0.62 (157), s 0.89 / 0.90, d 0.91 / 0.92, ch 0.64 / 0.53, sh 0.73 / 0.44. The excess comes from s, d, t and sh before common stems (aiin, ol, or, ar, ain). These are exactly the A1 types. For dch, tch and pch the remainder is mostly *edy*, which is not a standalone word.

### A3 carry-over across the line break

Breaks: consecutive lines in the same paragraph, the second line eligible. Null: next-line first words permuted among the breaks of the same page, 2,000 permutations. The within-line reference is the same C1 on adjacent words inside lines, with a within-line permutation null.

| corpus | breaks | C1 MI | C2 join | C3 copy | carry-over (Holm) | within-line C1 (z) |
|---|---|---|---|---|---|---|
| **Voynich** | 3,283 | 0.0641 / 0.0641 (+0.0) | 0.0122 / 0.0118 (+0.2) | 0.0256 / 0.0206 (+2.2) | **no** (C3 Holm p 0.10) | 0.214 (+160) |
| shuffled | 3,294 | 0.0838 / 0.0723 (+2.3) | 0.0225 / 0.0245 (-0.9) | 0.0455 / 0.0442 (+0.4) | no | 0.021 (-0.3) |
| Timm fake | 3,311 | 0.0600 / 0.0584 (+0.3) | 0.0272 / 0.0282 (-0.5) | 0.0613 / 0.0461 (+4.9) | yes (copying) | 0.022 (+0.5) |
| Bede (Voynich skeleton) | 3,320 | 0.0947 / 0.0623 (+6.6) | 0.0012 / 0.0014 (-0.4) | 0.0021 / 0.0078 (-3.9) | yes | 0.030 (+39) |
| Dante (Voynich skeleton) | 3,320 | 0.1916 / 0.0588 (+29.9) | 0.0244 / 0.0205 (+1.8) | 0.0190 / 0.0446 (-8.2) | yes | 0.154 (+191) |
| encrypted Bede | 3,320 | as Bede | | | yes | |
| Portuguese print, hyphens removed | 419 | 0.524 / 0.401 (+4.4) | **0.081 / 0.007 (+19.1)** | 0.014 / 0.034 (-2.4) | yes | 0.101 (+9.3) |
| German Herbarium | 1,615 | 0.296 / 0.234 (+5.3) | 0.0043 / 0.0009 (+4.8) | 0.001 / 0.016 (-5.0) | yes | 0.132 (+28) |
| Pliny (edition lines) | 56,736 | 0.0253 / 0.0085 (+41.7) | 0.0014 / 0.0020 (-3.5) | 0.001 / 0.005 (-12.3) | yes | 0.021 (+115) |
| Della Pittura | 1,990 | 0.140 / 0.099 (+5.7) | 0.0015 / 0.0035 (-1.6) | 0.003 / 0.015 (-4.9) | yes | 0.093 (+48) |
| HYP | 5,823 | 0.125 / 0.047 (+24.6) | **0.080 / 0.004 (+93.1)** | 0.001 / 0.005 (-4.0) | yes | 0.032 (+31) |
| SIGN | 3,294 | (-0.5) | (-1.3) | (+0.4) | no | (-0.2) |
| LEX | 3,294 | (+1.6) | (-1.1) | (-0.2) | no | (0.0) |

- The C1 reference row matters more than the C1 test. In natural text, a line break falls between two words of running text, so the dependence between word end and word start continues across it. In Voynich the within-line dependence is the strongest of any corpus (z +160), and across the break it vanishes completely.
- Timm's C3 (+4.9) shows that a self-citation process copies across the break. The within-page null does not remove local copying. Voynich's C3 (+2.2) is about half that size and does not survive Holm.
- Commonest Voynich edge pairs that would form an attested word: ol|daiin (6), y|sho, dal|daiin (2 each). These are rare and at chance level.

## Part B: twins as a copying process

Twin pairs: the round-36 `find_pairs` with qo/o (initial) and ch/sh (any position), as for M12/M13. Null: 30 within-page shuffles. "Close" = an earlier twin within 3 lines.

| corpus | twin events | median token distance (null) | share ≤ 1 line (null, z) | identical ≤ 1 line (null, z) | later form rarer (null, z) | qo/o earlier is o (null) | first on page is commoner (null, z) | slot rate first / middle / last (null) | first − middle z |
|---|---|---|---|---|---|---|---|---|---|
| **Voynich** | 6,099 | 40 (43.2) | 0.248 (0.214, +6.2) | 0.292 (0.249, +11.4) | **0.475 (0.475, +0.1)** | **0.499 (0.509)** | 0.549 (0.568, -1.8) | 0.040 / 0.099 / 0.036 (0.063 / 0.078 / 0.079) | -8.0 |
| Timm fake | 801 | 31 (40.3) | 0.266 (0.221, +3.4) | 0.437 (0.219, +66) | 0.438 (0.459, -1.0) | 0.463 | 0.645 (0.622, +0.9) | 0.010 / 0.012 / 0.017 | -0.4 |
| r47 gsc_EO | 2,164 | 34 (49.9) | 0.209 (0.171, +5.6) | 0.173 (0.166, +2.1) | 0.521 (0.464, +4.0) | 0.487 | 0.696 (0.629, +4.4) | 0.013 / 0.029 / 0.058 | -6.4 |
| gsc_TM | 3,263 | 32 (54.6) | 0.247 (0.166, +15.2) | 0.175 (+3.9) | 0.536 (+5.9) | 0.493 | 0.730 (+8.4) | 0.049 / 0.053 / 0.055 | +0.4 |
| gsc_LSV_LE_TM4 | 3,213 | 31 (55.5) | 0.240 (0.164, +12.6) | 0.166 (+2.6) | 0.561 (+7.1) | 0.476 | 0.726 (+9.4) | 0.040 / 0.054 / 0.051 | -2.5 |
| gsc_LSX_LE_TM4 | 3,157 | 32 (56.2) | 0.231 (0.160, +13.3) | 0.171 (+2.1) | 0.567 (+8.2) | 0.519 | 0.773 (+9.4) | 0.029 / 0.053 / 0.043 | -7.8 |
| sc_k3_LSV_LE_TM | 3,070 | 26 (54.4) | 0.280 (0.163, +22.5) | 0.312 (+39.6) | 0.417 (-1.0) | 0.508 | 0.659 (+1.7) | 0.037 / 0.057 / 0.055 | -5.9 |

All nine round-51 settings: `results51/twins.json`. The other gsc settings fall between the rows shown.

- **Distance:** Voynich twins are only weakly local (ratio 1.16 within one line, median 40 tokens against 43 in the null). The simulators' twins are strongly local (ratio 1.4 to 1.7, median 26 to 37 against about 55), because they are produced by copying from the previous 3 lines. Voynich twins are no more local than identical repeats.
- **Direction:** none in Voynich. The grille+self-citation simulators show the copy signature: the later form is rarer and the first form on the page is the commoner one. sc_k3 (fresh share 0.10) has none, because its copied forms dominate their pages.
- **Position:** Voynich line-first and line-last words are rarely twins of recent words. Mid-line words are twins more often than in shuffles (z +13.7). The simulators reproduce the line-start depletion only when a line-start rule replaces the first word. None reproduces the line-end depletion.

### B4 simulators with position-dependent edits

Nine settings × 10 seeds plus a seed-10 target. They are scored with the round-37 fingerprint (M1-M23 and the 15b distance) plus the round-47 X1-X4. Voynich values and split sd are from round 47. Round-47 hybrids are comparison rows. All metrics: `results51/tables.md`.

| rank (of 25) | setting | line start | TM | M1-M23 | excl. weak | unrep-8 | focal 4 | focal reproduced | X1-X4 | D | 15b D |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | grille_cell_EO (r47) | O | - | 12 | 9 | 3 | 0 | - | 1 | 5.70 | 19.32 |
| 4 | **gsc_LSV_LE_TM4** | LSV | 0.4 | **7** | 6 | 2 | **2** | M11, M13 | 3 | 5.79 | 1.74 |
| 5 | gsc_LSX_LE_TM4 | LSX | 0.4 | 7 | 6 | 2 | 1 | M13 | 3 | 6.43 | 1.83 |
| 8 | gsc_LSV_LE_TM | LSV | 0.2 | 6 | 6 | 2 | 2 | M11, M13 | 3 | 5.83 | 1.71 |
| 9 | gsc_LSX_LE_TM | LSX | 0.2 | 6 | 5 | 2 | 1 | M13 | 4 | 5.97 | 1.80 |
| 11 | sc_k3_LSV_LE_TM | LSV | 0.2 | 6 | 5 | 1 | 1 | M11 | 3 | 6.56 | 2.01 |
| 14 | gsc_LE_TM | - | 0.2 | 5 | 4 | 1 | 1 | M13 | 3 | 6.01 | 1.79 |
| 16 | gsc_TM | - | 0.2 | 5 | 4 | 1 | 1 | M13 | 2 | 6.60 | 1.76 |
| 20 | gsc_LSP_LE_TM | LSP | 0.2 | 4 | 3 | 0 | 0 | - | 3 | 6.39 | 1.88 |
| 25 | sc_k3_LSX_LE_TM | LSX | 0.2 | 2 | 1 | 0 | 0 | - | 4 | 6.93 | 2.13 |

Focal metrics, mean (z):

| metric | Voynich | gsc_LSV_LE_TM4 | gsc_LSV_LE_TM | gsc_LSX_LE_TM | sc_k3_LSV_LE_TM | gsc_TM |
|---|---|---|---|---|---|---|
| M11 line-initial enriched | 17 | **16.2 (0.3)** | **16.8 (0.1)** | 1.1 (7.5) | **18.7 (-0.5)** | 0.0 (9.7) |
| M12 qo/o twin share | 0.535 | 0.465 (3.4) | 0.460 (3.3) | 0.448 (3.9) | 0.393 (7.6) | 0.465 (3.0) |
| M13 ch/sh twin share | 0.252 | **0.273 (-1.1)** | **0.245 (0.4)** | **0.228 (1.8)** | 0.214 (3.5) | **0.247 (0.3)** |
| M22 line-last JS | 0.065 | 0.041 (4.0) | 0.039 (6.3) | 0.041 (6.6) | 0.039 (6.8) | 0.001 (21.8) |
| M10 line-final enriched | 15 | 1.9 (12.7) | 2.1 (8.7) | 2.3 (9.9) | 3.1 (9.7) | 0.0 (20.7) |
| M21 line-first JS | 0.141 | 0.014 (12.1) | 0.011 (15.1) | 0.074 (6.7) | 0.010 (15.8) | 0.002 (17.7) |

- **M11 needs a small line-start vocabulary.** Prefix rules on any word (LSP), or on the locally commonest word (LSX), spread line-first words over too many types. The real types are prefix + globally common word (aiin, ol, or, ar). A rule of the form "one of s, d, t + one of a few stems" was not in the preregistered grid. LSV's lexicon is the closest preregistered stand-in.
- **The twin mutation fixes M13 but not M12.** It also makes twins too local and directional (Part B table), which Voynich's twins are not. The qo/o share stays at 0.44 to 0.47.
- **M22 sits between the round-47 rate and the round-51 rate.** At 0.17 the end marker gives M23 and X2 (0.19 lines ending m/g) but too little last-slot distinctiveness (0.04). In Voynich the line end is more distinct than an m/g substitution alone makes it. The -r/-l depletion (round 47) is a likely extra part, and was not modelled.
- The doubling and one-glyph adjacency ratios (M8, M9) fail in every gsc variant (0.6 / 0.9 against 1.27 / 1.37), as in round 47. sc_k3 variants keep M8 but lose h2 and type/token badly.

### G3-style separability and positive control

Nearest centroid on standardized M1-M23 + X1-X4, train seeds 0-6, test 7-9, over the 9 round-51 settings and the 16 round-47 hybrids. Line-start-rule accuracy over the round-51 test corpora: **1.00** (pass, ≥ 0.80). TM accuracy: 0.78. Setting accuracy: 0.78 for new settings, 0.88 overall. The errors are all TM vs TM4 within the same line-start rule. Voynich's nearest centroid is round-47 gsc_P_EO (a resemblance, not a test). Positive control: own setting first in 8 of 9 targets (gsc_LSX_LE_TM's target is ranked second, behind its TM4 twin), own ≥ 19 of 23 in 9 of 9, both in 8 of 9 (pass, ≥ 7).

## D1: consecutive lines avoid the same opening glyph (#240)

Pairs are lines k and k+1 on the same page, both paragraph text, neither paragraph-initial, first words without `@`. Statistic: share of pairs with the same first unit. Null: first units permuted among the page's non-paragraph-initial lines with the pair structure fixed, 2,000 permutations (1,000 in strata).

| test (Voynich) | pairs | observed | null | z | p |
|---|---|---|---|---|---|
| first unit, lag 1 | 2,642 | 0.077 | 0.148 | **-11.2** | 0.0005 |
| lag 2 | 2,508 | 0.173 | 0.150 | +3.6 | 0.0005 |
| lag 3 | 2,404 | 0.160 | 0.151 | +1.3 | 0.18 |
| lag 4 | 2,221 | 0.159 | 0.152 | +1.0 | 0.33 |
| lag 1, paragraph starts included | 3,882 | 0.061 | 0.119 | -12.4 | 0.0005 |
| lag 1, lines starting p pch dch tch t s y d removed | 597 | 0.069 | 0.273 | -12.3 | 0.0005 |
| lag 1, the 20 enriched types removed | 1,741 | 0.070 | 0.159 | -11.1 | 0.0005 |
| identical first word, lag 1 | 2,642 | 0.006 | 0.010 | -2.2 | 0.03 |
| unit after the first unit (prefix stripped) | 2,465 | 0.151 | 0.161 | -1.5 | 0.14 |
| second word's first unit | 2,615 | 0.192 | 0.174 | +2.9 | 0.004 |
| last word's last unit | 2,642 | 0.249 | 0.248 | +0.2 | 0.87 |

| stratum | pairs | observed | null | z |
|---|---|---|---|---|
| Currier A | 1,083 | 0.047 | 0.137 | -9.5 |
| Currier B | 1,518 | 0.099 | 0.157 | -6.9 |
| hand 1 | 1,017 | 0.046 | 0.138 | -9.4 |
| hand 2 | 906 | 0.083 | 0.153 | -6.5 |
| hand 3 | 596 | 0.116 | 0.160 | -3.3 |
| hand 4 / 5 | 42 / 62 | 0.071 / 0.081 | 0.138 / 0.110 | -1.5 / -0.8 |
| herbal | 1,108 | 0.047 | 0.133 | -9.2 |
| stars | 578 | 0.125 | 0.164 | -2.8 |
| biological | 573 | 0.086 | 0.167 | -6.0 |
| pharmaceutical | 136 | 0.044 | 0.143 | -3.6 |

| control | pairs | observed | null | z |
|---|---|---|---|---|
| shuffled Voynich | 2,640 | 0.141 | 0.137 | +0.5 |
| Timm fake | 2,650 | 0.178 | 0.148 | +5.1 |
| Bede / encrypted Bede (initial letters) | 2,686 | 0.075 | 0.073 | +0.4 |
| Dante | 2,686 | 0.064 | 0.070 | -1.2 |
| Portuguese print | 355 | 0.065 | 0.062 | +0.3 |
| German Herbarium | 1,524 | 0.083 | 0.074 | +1.4 |
| Pliny (edition lines) | 53,356 | 0.071 | 0.069 | +2.3 |
| Della Pittura | 1,902 | 0.080 | 0.078 | +0.3 |
| **ALT** (shuffled + opening sign different from the previous line's, positive) | 2,640 | 0.050 | 0.096 | **-8.7** |

The line-start vocabulary/prefix finding does not explain D1. The avoidance is strongest where the prefixes are weakest (Currier A, hand 1, herbal). It is larger, not smaller, among lines that start with o, qo, ch, sh, k and the other non-excess units (0.069 against 0.273). It survives removing the enriched types. It concerns only the first glyph: the glyph after a prefix shows nothing. The pattern is "not the same opening as the line above, often the same as two lines above". No control language shows it, and Timm and Pliny lean the other way.

## Controls

- **M11 check:** the all-lines enrichment count recomputed here is 17, equal to round 37's M11.
- **A2:** SIGN gives PSTRIP z +4.5 (pass, ≥ 3). LEX gives VNEW z +16.8 with PSTRIP z -2.9 (pass). The shuffled Voynich gives VNEW -0.3 and PLINE +0.1, but **PSTRIP +2.04**, just over the preregistered |z| < 2. The shuffle moves words between lines of a page, while the null permutes within a line. A z of 2 in one of 39 control statistics is within what chance gives. The Voynich value (+9.0) is 4.4 times larger, and the length-matched expectation is also below the observed value. This is recorded as a marginal control failure, not hidden.
- **A3:** HYP is significant on C2 (+93; pass). The shuffled Voynich is significant on none after Holm (C1 +2.3, Holm p 0.06; pass). The texts with real line breaks show what natural line breaks look like (C1 z +4 to +42).
- **B1-B3:** within-page shuffles (30 seeds). The Timm fake shows copying locality for identical words (+66) but none in slot rates.
- **B4:** positive control passes (8 of 9). G3-style line-start-rule accuracy 1.00.
- **D1:** ALT detected (z -8.7). All language controls and the shuffle are null in the avoidance direction.

## Limits

- The simulators are built with knowledge of the target (opener units, m:g ratio, line-end rate, lexicon size, line-start probabilities), and the best of a 9-setting grid is reported. "Reproduces" means "can be made to reproduce".
- LSV reproduces M11 with a lexicon of random Voynich-like words. The real line-start words have prefix + common-stem structure that LSV does not have. That combination was not preregistered and was not run.
- The texts with real line breaks are prints and modern editions. Only the Portuguese print has marked hyphenation, and only the German Herbarium has unmarked splits. No Latin or Italian manuscript transcription with scribal line breaks exists locally.
- The carry-over test sees only the edge words. A continuation that the transcription does not show as two word fragments would be invisible.
- A2 depends on the 10b units. A prefix inside a multi-glyph unit (the q of qo, the d of dch) is not separable, so dchedy/tchedy count as "dch/tch + edy".
- Twin statistics depend on the round-36 pair definition (types present anywhere in the corpus). Direction tests use corpus frequency as "commoner".
- D1 was added after the preregistration (deviation D1). It follows an exploratory round-50 result and was run once, as described here. Ten seeds per simulator setting.
- No meanings are assigned.

## Deviations (2026-11-21)

- **D1.** Added after the prereg, at the coordinator's request (issue #240, round-50 exploratory finding): the consecutive-line opening-glyph test (`515_alternation.py`), with within-page null, lags 2-4, strata, controls including the ALT positive scribe, and the vocabulary/prefix checks. Not in the preregistration.
- **D2.** Stratum A2 tests used 300 permutations and D1 strata 1,000 (the prereg fixed 1,000 for the main A2 test only).
- **D3.** B1-B3 were run on all nine round-51 settings (seed 0) and on round-47 gsc_EO, not only on "the best" setting, because the best was not known when the twin script ran.
- **D4.** Bede gets no twin statistics in B1-B3, as stated in the prereg. Dante and encrypted Bede were not run for B1-B3 either.
