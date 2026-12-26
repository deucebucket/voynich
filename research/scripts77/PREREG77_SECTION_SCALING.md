# Round 77 preregistration: token-matched section comparison (genre-like or parameter-like?)

Written 2026-11-21, before any round-77 section comparison. Refs #293 (bifolium-block null), the outside audit `docs/review/gemini_audit_2026-11-21.html`. Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

The 25 "stars/recipes" pages (Currier B, mostly hand 3) hold about as many tokens as all 129 herbal pages (10,890 vs 11.5k), and the biological section adds 6.8k, so every pooled statistic is dominated by two sections. Earlier rounds compared sections at unequal size, or pooled them. Hapax rate, type/token growth, top-word concentration and h2 all depend on sample size and on how much of the sample comes from one scribe.

Question: at equal token counts, how do sections differ, and is the difference **genre-like** (vocabulary-driven, as between the chapters of a real compendium) or **parameter-like** (a whole-distribution shift, as from re-running one generator with different settings)? And do the differences exceed what drift along the writing order produces (#293)?

Already looked at before this file (not comparisons): token counts per section x Currier cell; the ZL page headers (`$Q`, `$B`) giving 51 bifolium units (4 pages each, one extra unit for the fold-out); wall-clock cost of the metrics; the metric values of 20 herbal-A windows (a speed check of the code, nothing between sections).

## Data

- Voynich: `lib10.load_corpus("voynich_running", version="10b")`, 35,070 tokens, 207 pages.
- **Unit** = bifolium (Q, B) from the ZL headers (`scripts42/common42.py::zl_headers`; the fold-out `fRos` is its own unit), in manuscript order. **Cell label of a unit** = majority (section, Currier) of its tokens; tokens with Currier None count as the modal Currier of their section. Cells and all later analysis use these bifolium labels (the null permutes the same labels), so observed token counts differ slightly from the token-level cells (herbal A 8,244, biological B 6,820, stars B 10,890, herbal B 3,275, pharmaceutical A 2,339, text-only B 2,160, stars A 798, others smaller).
- Tiers N = 1,000, 2,000, 5,000 tokens. A cell enters tier N only with at least 1.1 N tokens: N=1000 six cells (herbal A, herbal B, text-only B, biological B, pharmaceutical A, stars B); N=2000 five (text-only B drops); N=5000 three (herbal A, biological B, stars B).
- Hand is not a label (hand is nested in cells: stars B is nearly all hand 3). Reported as a caveat: section, Currier and hand are confounded.

## Draws

A draw is a contiguous run of N tokens in the cell's manuscript-ordered token stream (circular), starting at a random page start. 200 draws per cell per tier. Draws from one cell overlap when N is a large share of the cell, so the within-cell spread of draws (reported) understates sampling noise at N=5000; the block null below does not rely on it.

## Metrics (per draw)

Frequency profile F: **hapax** (share of types occurring once), **heaps** (slope of log V(n) on log n at n = N/10 ... N), **zipf** (OLS slope of log frequency on log rank, ranks 1-100), **top50** (token share of the 50 commonest types).
Glyph form G: **h2** (`lib10.H2`, round-1 definition, no word boundary), **wlen** (mean units per word), **f1** (one-glyph boundary F1, round 44/74 definition, `scripts74/common74.py::f1_summary`).
Line edge E: **prefix** (share of line-first, non-paragraph-initial tokens that are a prefix in {s, d, t, o, sh} plus a stem in {aiin, ain, air, ar, or, ol, shedy, o}; round 51/53 sets, fixed in advance), **mg** (share of line-last tokens ending in m or g). E is not defined for the Culpeper control (its source has no line breaks).

**Lexicon-restricted form metrics.** For a pair of cells, S = types with at least 3 occurrences in each cell. h2 and wlen are recomputed on the first 0.4 N tokens of a draw whose type is in S (draws with fewer are dropped). If a form shift survives on shared vocabulary, it is not carried by section-specific words.

## Null: bifolium-block label permutation (#293)

The sequence of bifolium cell labels (manuscript order) is cut into consecutive blocks of b bifolia (random offset), and blocks of equal length are permuted among positions, each block keeping its internal label pattern. This keeps contiguity (drift along the writing order) at scale b and destroys which section sits where. Primary b = 2, sensitivity b = 1 and b = 4. Pseudo-cells hold the tokens of the bifolia that carry the permuted label; a replicate where a cell falls below N tokens is skipped (count reported). 1,000 replicates per tier, 10 draws per pseudo-cell per replicate, same metrics, same restricted metrics (S recomputed on the pseudo-cells).

Statistic for pair (A, B) and metric m: Delta = mean draw value in A minus in B. Observed Delta uses the 200 draws; null Delta uses 10 draws (noisier, so conservative). z = (Delta_obs - mean of null Delta) / sd of null Delta; p two-sided from the normal approximation (empirical exceedance reported next to it, and the null's empirical 95th percentile of |z| is reported to check normality). **Holm at 0.05 across all pairs x metrics of a tier** (restricted h2 and wlen included as extra tests of the same family).

Secondary null (reported, not used for the class): within-section page-block resampling, i.e. the sd of draw means across 20 disjoint half-splits of each cell's bifolia (first vs second half of the cell in manuscript order), as a check that the between-cell differences are larger than the drift inside a cell.

## Classification of a pair at a tier

Let sig = metrics significant after Holm (whole draws), sig_r = restricted h2/wlen significant after Holm.
- **none**: sig is empty.
- **parameter-like**: at least two distinct metrics of G and E are in sig, and at least one of them survives (an E metric, or an h2/wlen in sig_r).
- **genre-like**: sig is non-empty and the parameter-like condition fails (the shift sits in the frequency profile, or the form shifts vanish when restricted to shared vocabulary, or only one form/line metric moves).

This is a decision rule on distribution statistics; it reads vocabulary re-weighting as genre-like. It cannot see meaning and says nothing about meaning.

## Controls (a method is "validated" only if every control below is classified as stated)

1. **Genre-like, real compendium:** Culpeper, *Pharmacopoeia Londinensis* (`data62/culpeper_tokens.json`, simples 26,312 tokens vs compounds 92,230; units are letters; units for the null are 2 consecutive pages). Must be **genre-like in at least 2 of 3 tiers and never parameter-like in 2 or more tiers**. E metrics are not defined; "parameter-like" needs two G/E metrics, i.e. two of {h2, wlen, f1}, with at least one in sig_r.
2. **Parameter-like, planted generator difference:** round-53 generator (`scripts53/sim53.py::generate`) base `gscL`, fit tables of `results53/fit.json`, parameters `params_for("gscL")`. Run A: rules `J TW LS ALT LE`, generator seed 7701. Run B: rules `J TW ALT` (no line-start prefix+stem rule, no line-end marker), seed 7702. Hybrid corpus: pages of the cell stars B are taken from run B, every other page from run A (same skeleton, same word source, only two line-grammar parameters differ). Pair stars B vs herbal A must be **parameter-like in at least 2 of 3 tiers** (tier 5000 has stars B, herbal A, biological B). The same pair in the pure run A (no plant) is reported next to it.
3. **No difference, within one source:** first half vs second half (by bifolium order) of herbal A, of biological B and of stars B; Culpeper compounds first vs second half; the pure run A, herbal A first vs second half. All must be **none** at every tier at which both halves hold at least 1.1 N tokens (halves have half the tokens, so N = 1,000 everywhere and N = 2,000 where a half holds at least 2,200 tokens).
4. **Explanation of what the generator controls cannot settle:** a generator run on per-section tables (run A as is, no plant) shows what section differences one parameter set produces when its word tables come from different sections; reported as information, no pass criterion.

If a control fails, the report says the method is not validated for that kind of difference and the Voynich classes are labelled exploratory.

## Outputs

`results77/*.json` (per tier: per-cell metrics mean/sd, per-pair Delta, z, p, Holm, class, restricted results, null skip counts and normality check), `results77/scaling.png` (per-metric means with the block null band for each cell and tier), `scripts77/REPORT77_SECTION_SCALING.md` (verdict first; controls; tables; limits). Scripts `scripts77/771_run.py`, `772_controls.py`, `773_report.py`. Seeds: draws 7701+, null 7711+; all fixed in code.

## Limits stated now

Sections, Currier languages, scribes and quires are confounded; the block null removes drift at scale b only; with 51 bifolia the number of distinct block permutations is large but the effective number of independent units is about 25; 200 draws overlap at N=5000; the genre/parameter rule is operational and is only as good as its controls.
