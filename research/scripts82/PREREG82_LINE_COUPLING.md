> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 82 preregistration: what the lag-1 line coupling is made of (issue #324)

Written 2026-11-21 and merged before any round-82 statistic is computed. Follows round 80 (`scripts80/REPORT80_LINE_LAG.md`). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. "Entry-like", "copy-like" and "drift-like" name statistical profiles, not genres or mechanisms proven for the manuscript.

## Why

Round 80 (secondary reading) found that neighbouring Voynich lines in a paragraph share interior words and one-edit variants beyond a position-stratified within-page line shuffle (full corpus, lag 1: LEX z +6.3, ED1 z +12.2), fading by lag 3, in every section x Currier cell, with no rhyme or length period. Three readings fit that profile:

- **(a) parallel entries / topic continuity.** Consecutive lines are about the same thing, or are built on the same frame. Predictions: shared material sits in the same slot (both line-initial, both line-final, same relative position, same order); shared items are frequent, content-like types; coupling is stronger within a paragraph than across a paragraph break; it drops where a drawing separates the lines.
- **(b) local copying.** The writer (or a generator) takes words from the line(s) just written and varies them. Predictions: shared material at arbitrary positions; one-edit variants have a direction (the later member is the mutated, rarer form); variant chains run across 3 lines; copied spans of 2+ words; no paragraph-break drop when copying ignores paragraphs (as the round-53 `gsc3` does).
- **(c) page-level vocabulary drift.** The pool of words changes smoothly down the page. Prediction: lag 1 is no more alike than a local, detrended baseline built from lines at distance 2-3 around the same pair.

Known before this file (disclosure): round 80's tables (every number quoted above, the controls' L1 values); K47 (rounds 37/51/54: same-line twins show no copy direction); K19 (near-copy locality). For this file I computed only descriptive counts on Voynich: locus-type counts in corpus 10b (`*` locus = text resumed after an interruption: 6 lines inside a paragraph; `=` = 46 lines), the number of `<->` (in-line drawing interruption) marks in `ZL3b-n.txt` (627 lines), and the 8 multi-piece paragraphs in round 69's `data69/textpos_*.json`, of which 3 are real vertical breaks between consecutive lines. No round-82 measure has been computed on any text.

## Texts

Builders are round 80's (`common80.build_all`, `801_lag.make_rp`), same caps (4,130 lines) and layouts.

- **Voynich:** `voynich_running`, corpus 10b; full corpus primary; cells herbal A, stars B, biological B (the three powered cells of round 80) reported.
- **Entries:** `inventories`, `accounts`, `price_lists`, `litany` (generic 6-line paragraphs), `herbal_entries` (paragraph = one herbal entry cut into 8-word lines; real entry boundaries).
- **Prose:** `bede` (Voynich skeleton), `pliny` (generic layout), `herbarium` (own lines and paragraphs).
- **Verse (reported only):** `tang` (paragraph = poem, real boundaries).
- **Copy generators:** round-53 `gsc3` base with the grille pointer re-drawn at every line start (round-80 D1 fix, so copying is the only line coupling) and the copy probability (0.70 in round 53) set to r = 0.05, 0.10, 0.20, 0.35, 0.70: `gsc3rp_r05` ... `gsc3rp_r70`. Copying takes a word from the previous 3 lines of the page (any paragraph) and applies 1 or 2 unit edits. Also `timm` (round 51). `LG_gscL_rp_s0` (round-80 line-independent generator) as the flat generator baseline.
- **Topic-drift simulation:** `drift_s{10,20,40}`: Voynich skeleton (same pages, paragraphs and line lengths); for each page, every word type of that page gets a latent position u ~ U(0,1); line i of n gets x = (i + 0.5) / n; each word is drawn with replacement from the page's own token pool with weight exp(-(u - x)^2 / (2 sigma^2)), sigma = 0.10, 0.20, 0.40 (page fractions); word order random. Seed 8201.
- **Negative:** `shuffled` (tokens shuffled within page).
- **Planted positive controls on real Voynich** (seed 8202, rate 0.15 of within-paragraph lag-1 pairs):
  - `plant_slot`: one word of line n copied unchanged into line n+1 at the same relative slot (target index = round(j (len_b - 1) / (len_a - 1)); first stays first, last stays last).
  - `plant_any`: one word of line n copied unchanged to a uniformly random position of line n+1.
  - `plant_span`: two consecutive words of line n copied unchanged, as a pair, to a random position of line n+1 (lines of >= 3 words).
  - `plant_dir`: one word of line n copied with one unit edit (round-53 `edit` operator) to a random position of line n+1.

**Calibration of the copy and drift strengths (before any Voynich round-82 measure).** For each `gsc3rp_r*` and `drift_s*` the round-80 adjacency statistics LEX L1 and ED1 L1 (same definitions, page null) are computed. The copy rate and the sigma whose (LEX L1 z, ED1 L1 z) is nearest Voynich's round-80 (+6.3, +12.2) in Euclidean distance are the **calibrated** copy generator `gsc3_cal` and drift simulation `drift_cal`. The full rate ladder is reported.

## Pairs

Lag-1 pair = lines n and n+1 in the same paragraph on the same page (round 80). Across-break pair = the last line of paragraph p and the first line of paragraph p+1 on the same page. All words count (first and last included) unless a measure says "interior". Stop list = the 10 most frequent word types of the text, removed from every word-sharing measure. Relative position of word j in a line of L words: j / (L - 1) (0 for L = 1).

## Measures

**M1 Slot alignment (reading a).**
- `DPOS_x`: over exact shared types of lag-1 pairs (first occurrence in each line), mean |relpos_A - relpos_B|. Lower = aligned. (Uniform independent positions give 1/3.)
- `EDGE_x`: share of those shared types that are first in both lines or last in both lines.
- `DPOS_e`: the same as DPOS_x over one-edit pairs (type in A, type in B, edit distance 1 over units).
- `ORDER`: over lag-1 pairs with >= 2 exact shared types, share of shared-type pairs that keep their order (concordant).
- Reported: `DPOS_x(excess)` = (obs sum - null-mean sum) / (obs count - null-mean count), the alignment of the shared words in excess of the page baseline, with a page bootstrap 95% CI (1,000 resamples).
- `FREQ`: mean log10 corpus frequency of exact shared types at lag 1, against the null (reported; "content-like frequent types" is read from it but it carries no verdict weight).

**M2 Copy direction (reading b).**
- `DIR`: over one-edit pairs (a in line n, b in line n+1) whose two forms have unequal whole-text frequency, the share in which the later form b is the rarer. 0.5 = no direction. Copying with mutation predicts > 0.5.
- `HAPAX`: share of those pairs in which b is a whole-text hapax minus the share in which a is (reported).
- `CHAIN`: count of (a in line n, b in line n+1, c in line n+2, same paragraph) with ed1(a, b) and ed1(b, c), per triple of lines.

**M3 Copied spans (reading b).**
- `SPAN_x`: shared contiguous word bigrams (exact, stop words kept inside bigrams) per lag-1 pair.
- `SPAN_f`: fuzzy bigrams: (a1 a2) in A and (b1 b2) in B with each position equal or at edit distance 1, not both equal.
- Reported: count of shared spans of length >= 3.

**M4 Paragraph boundary (reading a).** LEX and ED1 (round-80 definitions: interior words, stop list) on across-break pairs vs lag-1 within-paragraph pairs. For each set: excess = obs mean - null mean, ratio = obs / null mean. Statistic `PARDROP` = excess_within / null_within - excess_across / null_across (relative excess within minus across), with its null distribution from the same permutations. Topic continuity with real entry boundaries predicts PARDROP > 0; copying that ignores paragraphs predicts PARDROP ~ 0. Only texts with real paragraphs (Voynich, `herbal_entries`, `herbarium`, `tang`, the generators and planted texts on the Voynich skeleton whose paragraphs are Voynich's) are read; generic-layout texts are reported as "not applicable".

**M5 Drawing gaps (reading a, descriptive).** (i) **Vertical gaps:** consecutive lines of one paragraph separated by a drawing: round-69 multi-piece paragraphs whose pieces are consecutive line numbers (3 pairs) plus corpus-10b `*` loci inside a paragraph (6 lines). Expected < 30 pairs: reported as descriptive counts (obs vs null mean), not tested. (ii) **In-line interruptions:** lines with a `<->` mark in `ZL3b-n.txt` (a plant stem or drawing splits the line). LEX and ED1 excess at lag 1 for pairs where both lines are interrupted vs pairs where neither is; reported with permutation z; no verdict weight (it is a layout covariate, not a separation of lines).

**M6 Drift-detrended coupling (reading c).**
- `DT` (triplet baseline, the "-1/+2" design): for page-consecutive lines n-1, n, n+1, n+2 on one page, DT = S(n, n+1) - [S(n-1, n+1) + S(n, n+2)] / 2, averaged over all such n; S = LEX or ED1 (interior words, stop list). A smooth page-level drift makes the two distance-2 pairs, which straddle the same stretch, almost as alike as the lag-1 pair: DT ~ 0. Local coupling gives DT > 0.
- `DTW` (moving window): DTW = S(n, n+1) - mean of S(n, m) over lines m on the page with |m - n| in {2, 3} (both sides), averaged over n. This is the moving-window topic baseline: the local vocabulary neighbourhood of line n, excluding its immediate neighbours.
- Both are computed on page-consecutive lines regardless of paragraph (the drift is a page property).

## Nulls

- **Primary: page, position-stratified** (round 80): line contents permuted within page among positions of the same class (paragraph-first, -last, -middle, single); 200 seeds (numpy Generator, seed 8200). z = (obs - mean) / sd; normal p.
- **Direction null (DIR, HAPAX):** page flip: each page's line order reversed independently with probability 1/2 (equivalently its later-rarer and earlier-rarer counts are swapped); 10,000 draws; two-sided empirical p and z against the flip distribution.
- **Secondary: bifolium** (Voynich only, for M1-M3 and M6): the same permutation within bifolium (Zandbergen Q + B), and the flip null by bifolium. Reported as a robustness check: the primary result is kept only if the bifolium z has the same sign and |z| >= 2.

## Instrument gate (read before any Voynich round-82 number)

- **G1 (slot):** `plant_slot` has DPOS_x z <= -3 and EDGE_x z >= +3; `plant_any` has |DPOS_x z| < 3 (copies at random slots are not aligned).
- **G2 (direction, chain):** `gsc3_cal` (and `plant_dir`) have DIR > 0.5 with flip z >= +3; `gsc3_cal` has CHAIN z >= +3.
- **G3 (span):** `plant_span` has SPAN_x z >= +3.
- **G4 (paragraph):** at least one of `herbal_entries`, `tang` has PARDROP z >= +3 (on LEX or ED1); `gsc3_cal` has |PARDROP z| < 3 on both.
- **G5 (drift):** `drift_cal` has LEX or ED1 L1 z >= +3 (it couples lag 1 against the page null) and |DT z| < 3 on both LEX and ED1 (the detrended baseline absorbs a smooth drift). `gsc3_cal` has DT z >= +3 on ED1.
- **G6 (negative):** `shuffled` has |z| < 3 on every M1-M3, M6 statistic and DIR flip |z| < 3.

Any gate that fails makes the readings that depend on it **inconclusive (instrument)**: G1 -> reading (a) slot criterion; G2 -> reading (b) direction/chain; G3 -> span; G4 -> paragraph criterion; G5 -> reading (c); G6 -> all. The others are still read.

## Voynich tests and Holm family

Primary family (full corpus, page null; one Holm family, alpha 0.01, two-sided normal p): DPOS_x, EDGE_x, DPOS_e, ORDER, DIR (flip null), CHAIN, SPAN_x, SPAN_f, PARDROP-LEX, PARDROP-ED1, DT-LEX, DT-ED1, DTW-LEX, DTW-ED1 (14 tests). Cells (herbal A, stars B, biological B) and M5 are reported with z, no Holm.

## Decision rule

Criteria (each counts only if it passes Holm, and the bifolium check where it applies):
- **A1 slot:** DPOS_x z <= -3 or EDGE_x z >= +3 (excess shared words sit in matching slots).
- **A2 paragraph:** PARDROP z >= +3 on LEX or ED1.
- **B1 direction:** DIR > 0.5, flip z >= +3.
- **B2 chain:** CHAIN z >= +3.
- **B3 span:** SPAN_x or SPAN_f z >= +3.
- **C-reject (drift insufficient):** DT or DTW z >= +3 on LEX or ED1 (lag 1 exceeds the local detrended baseline).

Verdict (stated in this order):
1. **Drift:** if no C-reject, "the lag-1 coupling is explained by a smooth page-level vocabulary trend at this resolution"; otherwise "a smooth drift does not account for the lag-1 excess".
2. **Entries vs copying:**
   - **entry-like** if A1 passes, B1 fails, and A2 passes or the paragraph test is underpowered (fewer than 200 across-break pairs);
   - **copy-like** if B1 and (B2 or B3) pass and A1 fails;
   - **mixed** if A1 and B1 both pass;
   - **unresolved** otherwise (for example neither A1 nor B1), with the profile described against the controls (the nearest control on the vector of z for DPOS_x, DIR, CHAIN, SPAN_x, PARDROP, DT is reported as a descriptive match, not a verdict).
The effect sizes are compared with `gsc3_cal`, the rate ladder, `drift_cal`, entries and prose.

## Outputs

`scripts82/common82.py` (texts, pair features, nulls), `scripts82/820_calibrate.py` (rate ladder and sigma ladder -> `results82/calibration.json`), `scripts82/821_measures.py` (M1-M6 for every text -> `results82/measures.json`), `scripts82/822_report.py` (gate, Holm, verdict, tables -> `results82/tables.md`, `results82/verdict.json`). CPU only, <= 3 processes, `nice -n 10`. Report: `scripts82/REPORT82_LINE_COUPLING.md`.
