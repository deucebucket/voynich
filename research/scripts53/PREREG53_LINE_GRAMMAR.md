# Round 53 preregistration: a line-grammar simulator family, fitted on half the quires, scored on the other half

Written 2026-11-21, before any round-53 measurement. Refs #155, #188, #240. Follows rounds 37 (`scripts37/`), 47 (`scripts47/REPORT47_LINE_HYBRIDS.md`) and 51 (`scripts51/REPORT51_LINE_START_TWINS.md`). Deviations go in a dated "Deviations" section at the end of the report, never silently.

No decipherment is claimed and no meanings are assigned. "Reproduces" keeps round 37's meaning: a simulator's mean lands within 2 combined sd of the Voynich value. It does not mean the manuscript was made that way.

## Why

Round 51 found that a Voynich line behaves like a closed unit: the word-end to next-word-start dependence is very strong inside a line (z +160) and exactly zero across a line break, unlike every natural text. Line-initial words are a prefix (s, d, t, o, sh) plus a very common stem (aiin, ain, air, ar, or, ol, shedy, o), with the bare stems depleted at the line start. Consecutive lines avoid the same first glyph and lines two apart repeat it (lag 1 z -11.2, lag 2 z +3.6). Line-final m/g is a fixed end marker (round 47). The qo/o and ch/sh twins have no copy direction and barely cluster. The best simulator so far reproduces 12 of 23 fingerprint metrics (round 47 `grille_cell_EO`); round 51's line-start vocabulary was the first to reproduce M11, and its first-glyph twin swap reproduced M13.

Question: does a simulator that generates every line as its own unit, with (a) a prefix+stem line-start rule, (b) first-glyph alternation between consecutive lines, (c) a fixed line-end marker and (d) twins as independent first-glyph variation, on top of the best word sources, reproduce more of the fingerprint than round 47, when its parameters are fitted on one half of the quires and it is scored on the other half? Which metrics still fail?

Already known before this file (not new measurements): all numbers quoted in "Why" (rounds 47 and 51, full corpus). No test below has been run, and no round-53 metric has been computed on any corpus.

## Data and the quire split

- Voynich: `lib10.load_corpus("voynich_running", version="10b")`, 35,070 tokens.
- Quire of a page: ZL page header `$Q` (`scripts42/common42.py::zl_headers`), `fRos` -> N (round 42 rule).
- **FIT half: quires D, E, G, N, O, S, T** (19,783 tokens; Currier A 5,406, B 14,377). **EVAL half: quires A, B, C, F, H, I, J, M, Q** (15,287 tokens; A 5,930, B 8,807). The split was chosen from metadata only (token count, Currier A/B and hand 1/2/3 shares, the two big B quires T and M on opposite sides), before any measurement. Hand 3 is almost entirely quire T, so it sits in FIT; biological (M) is in EVAL and pharmaceutical (O, S) in FIT. This is a real out-of-sample test across sections, not a random page split.
- Every simulator generates a whole corpus on the 10b skeleton (all pages, page-local processes need their pages). Scores are computed on the tokens of the half's pages only, for the simulator and for Voynich alike.

## New fingerprint entries (Y1-Y7)

Computed on any token list (a half or the full corpus). Line, eligible line and break as in round 51 (`common51.eligible_lines`, `common51.breaks`).
- **Y1 cross-line dependence (z):** mutual information between the last unit of a line's last word and the first unit of the next line's first word, over round-51 breaks; null: next-line first words permuted among the breaks of the same page (200 permutations); z.
- **Y2 within-line dependence (z):** the same MI over adjacent word pairs inside lines; null: word order permuted within each line (100 permutations); z. (Y1 near 0 with Y2 large is the "closed line" signature.)
- **Y3 line-start prefix+stem share:** share of eligible line-first tokens whose first unit is in P = {s, d, t, o, sh} and whose remainder (units 2..n joined) is in STEMS = {aiin, ain, air, ar, or, ol, shedy, o} (the round-51 remainders).
- **Y4 prefix+stem line-start ratio:** Y3 divided by the same share at line-middle positions of eligible lines (counts +0.5).
- **Y5 bare-stem line-start ratio:** share of eligible line-first tokens that are a bare STEM, divided by the line-middle share (counts +0.5).
- **Y6 first-glyph alternation, lag 1:** round-51 D1 statistic (`515_alternation.repeat_test` on first units, non-paragraph-initial lines), observed / within-page permutation null mean (200 permutations).
- **Y7 first-glyph alternation, lag 2:** the same at lag 2.

The full scored vector is M1-M23 (round 37) + X1-X4 (round 47) + Y1-Y7 = 34 entries. The headline count stays M1-M23, for comparison with round 47's 12 of 23.

## The line-grammar simulator

Each line is generated on its own. Word j of a line comes from a **word source**; the rules below are applied in this order.

Word sources (bases):
- **grille:** round-37 F4 grille, one 40-row prefix/core/suffix table per section x Currier cell (`grille_R40_cell`).
- **gscL:** grille words, but each non-first word of a line is, with probability 0.5, a copy of a word already written on the same line with 1-2 round-36 edits (`sim37.edit`); copying never reaches outside the line.
- **gsc3:** round-47 `gsc` (grille + copying from the previous 3 lines of the page, p_fresh 0.30); the only base whose words depend on earlier lines.
- **abbr:** round-37 F2 `abbr_heavy` (abbreviated Pliny) word stream; each line is a contiguous chunk taken from a random offset of the stream, so consecutive lines are unrelated text.

Rules:
- **J within-line junction:** for word j >= 2 of a line, 8 candidates are drawn from the source and one is chosen with weight (T[last unit of previous word][first unit of candidate] / P[first unit])^lambda, T and P estimated on FIT-half within-line word pairs (+0.5 smoothing). The first word of a line is never conditioned on the previous line. Not used for abbr (it keeps its own text junctions).
- **TW twins as independent first-glyph variation:** every source word starting with qo or o is switched to the other form with probability p_qo; every source word starting with ch or sh with probability p_ch. Independent of position and of any earlier word.
- **LS line start (first word of every non-paragraph-initial line):** (i) a bare STEM drawn by the source gets a prefix with probability c; (ii) otherwise, with probability q, the word is replaced by prefix + stem drawn from the FIT excess table; (iii) a word changed by neither has its first unit remapped by the FIT line-start first-unit excess map (a unit in deficit at the line start is changed with probability deficit/middle share into a unit drawn from the excess distribution; replace or prepend with probability 0.5 each). FIT estimates: excess table = for each (p in P, stem in STEMS), max(0, observed line-first count - line-first total x line-middle share of that word); q = sum of excesses / line-first total; prefix marginal from the table; c = max(0, 1 - observed / expected line-first count of bare STEMS); first-unit map from line-first vs line-middle first units of words not of prefix+stem form.
- **ALT alternation:** if the first unit of a non-paragraph-initial line equals the first unit of the previous line on the page (that line also not paragraph-initial), then with probability a the whole first word is regenerated (source, TW, LS) up to 20 times until it differs. Lag 2 is not fitted: it is a prediction.
- **LE line-end marker:** the last unit of each line's last word is remapped by the FIT line-end excess map (last units of last words vs last units of line-middle words, eligible lines as in round 47), with the same deficit/excess rule as LS (iii), replacing the last unit (or appending when the word has one unit).

Calibrated on FIT pages only (Voynich FIT value as target; seed-0 corpus per grid point; the grid value whose FIT statistic is closest to Voynich FIT is kept), in this order, one pass:
1. lambda in {0, 0.5, 1, 1.5, 2, 3}: within-line MI excess (observed minus mean of 10 within-line permutations).
2. p_qo in {0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5}: M12 qo/o twin share; p_ch in the same grid: M13 ch/sh twin share.
3. a in {0, 0.25, 0.5, 0.75, 1}: Y6.
Because M12 and M13 are calibration targets on FIT, their EVAL reproduction is out-of-sample but not independent of the fit; the report says so.

Settings (9; seeds 0-9 scored, seed 10 = planted target; generator seed 53000 + 100 x index + seed):
1 `LG_grille`, 2 `LG_gscL`, 3 `LG_gsc3`, 4 `LG_abbr` (all rules, abbr without J);
ablations of `LG_gscL` that keep its calibrated values and drop one rule: 5 `LG_gscL_noJ` (lambda 0), 6 `LG_gscL_noLS`, 7 `LG_gscL_noALT` (a 0), 8 `LG_gscL_noLE`, 9 `LG_gscL_noTW` (p_qo = p_ch = 0).
Comparison rows, run through the same half protocol with no refitting: round-47 `grille_cell_EO` (best so far, 12 of 23) and round-51 `gsc_LSV_LE_TM4` (best round 51).

## Scoring

- For a half h (EVAL headline, FIT for selection): Voynich value V_h on the half's pages; sd_V,h from 20 random page halvings of the half's pages (round-37 rule: sd = sd(A - B) / 2); simulator mean and sd over seeds 0-9 on the half's pages; z = (V_h - m) / sqrt(sd_seeds^2 + sd_V,h^2); reproduce if |z| <= 2; D = RMS |z| capped at 10 over M1-M23. Fingerprints use `common37.fingerprint(..., battery=False)` (no 15b distance on halves).
- **Selection:** the best line-grammar setting is the one with most M1-M23 reproduced on FIT, ties by D on FIT. **Headline:** its EVAL M1-M23 count against `grille_cell_EO`'s EVAL count under the same protocol. Also reported: EVAL counts for every setting, X1-X4, Y1-Y7, all 34, and which metrics fail.
- **Secondary, full corpus:** the four bases are also scored on the full corpus against round 47's Voynich values and split sd (comparable to round 47's 12 of 23), with parameters still from FIT only. For comparison rows the round-47/51 full-corpus records are used.

## Controls

- **Y metrics on controls (full corpus and EVAL half):** Voynich, Bede and Dante (lib10, Voynich skeleton), encrypted Bede, Timm fake (`common36.timm_tokens`, seed 36), within-page shuffled Voynich (10 seeds, mean and sd). Expected before any Voynich number is quoted: shuffled Y1 |z| < 2, Y6 and Y7 within 0.1 of 1, Y4 and Y5 within 0.3 of 1; Bede and Dante Y1 > 2 (natural text carries across line breaks, round 51).
- **Positive controls for the Y metrics:** round-51 HYP hyphenating scribe (Y1 > 3), SIGN line-start sign (Y4 above the shuffled value) and ALT alternating scribe (Y6 < 0.8). A failure is reported and the corresponding Y metric is marked unvalidated.
- **Fingerprint negative controls on EVAL:** Bede, Dante, Timm and shuffled Voynich scored like a setting (shuffled with its 10 seeds; single corpora with sd_seeds = 0). They should reproduce few metrics; the counts are reported.
- **Planted-target positive control:** for each of the 9 settings, seed 10 restricted to EVAL is the target, sd from 10 page halvings of it; pass if own setting ranks first (count, then D, over the 11 settings) and reproduces >= 19 of 23 in at least 7 of 9 targets.
- **G3-style separability:** nearest centroid on standardized EVAL vectors (all 34 entries), train seeds 0-6, test 7-9, over the 11 settings. Criterion: setting accuracy >= 0.80 over the 9 new settings' test corpora (each ablation must be distinguishable, so each rule leaves a measurable trace).

## Verdict rules

- "Line grammar improves on round 47 out of sample" if the selected setting's EVAL M1-M23 count exceeds `grille_cell_EO`'s EVAL count; "equal" or "worse" otherwise. The full-corpus count is reported next to round 47's 12 of 23.
- For each rule, its ablation shows what it buys (EVAL metrics lost when it is dropped).
- The new line metrics are "reproduced" by the same |z| <= 2 rule; the report names which line facts the grammar does and does not produce, especially Y1 (closed line), Y7 (lag-2 repeat, unfitted) and M22 (line-last distinctiveness).

## Limits stated in advance

- The simulators are built with knowledge of the target: the prefix set, the stems, the rule types and their order come from rounds 47 and 51 on the full corpus, so the EVAL half is not untouched by the design, only by the parameter values. "Reproduces" means "can be made to reproduce".
- The split puts hand 3 and pharmaceutical in FIT and biological in EVAL; section- or hand-specific behaviour may not transfer, which is part of what is tested.
- Halves have about half the tokens; enrichment counts (M10, M11) scale with size, for Voynich and simulators alike.
- Ten seeds per setting; the best of 9 settings is selected on FIT, not on EVAL.
- The word sources keep their known failures (grille vocabulary too small, h2 too high); the line rules cannot fix word-internal statistics.
