# Round 73 preregistration: room gradient for line-final m/g, with a reflowing scribe (issue #290)

Written 2026-11-21 and merged before any round-73 number is computed. Refs #290 (review proposal 3, `review/REVIEW_37_68.md` section 5 test 3; longer spec `review/parts/PART_A_*.md` section 5 item 2). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

Round 47's headline is that the line-final m/g class is a fixed end marker, not driven by space ("not tied to space"). The review (#298) found this fragile: the preregistered contrast (G lines vs O lines, -y lines left out) gives within-page z -1.58, but G lines vs all other lines gives z -2.36 (p 0.014), and the gap graded by last unit (m 4.7, n 6.4, y 9.5 glyph widths) points the same way. Round 47's margin rule E also had no reflow and fired on 39-99% of lines, so it was a weak stand-in for a scribe who abbreviates for space.

This round tries to falsify the headline. If m/g forms are driven by space, P(line ends in m/g) rises as the room left on the line falls, within a page (so within section x Currier x hand), and a scribe who re-wraps the same text at the page's own widths and abbreviates only when the next word does not fit should reproduce how often and where m/g lines occur, including the split between the two quire halves (round 53: X2 0.242 on FIT vs 0.144 on EVAL). A positional end marker predicts a flat curve.

Known before this file (disclosure): the round-47 Part A numbers (A1 gap means and z -1.58, A1 G share by gap third 0.19 / 0.19 / 0.11 fullest first, A2 z +1.36 and G share by fullness third 0.15 / 0.23 / 0.20 emptiest first, power control 81.5% at OR 2), the review's G-vs-all z -2.36, the round-53 X2 half values 0.242 / 0.144, and the eligible-line counts (3,337 eligible lines; 802 boxed lines on 90 pages, G 132, Y 282, O 388; overall G share 0.194). No within-page trend, odds ratio per third, reflow statistic or control statistic below has been computed by the author of this round.

## Data

- **Voynich**: `lib10.load_corpus("voynich_running", version="10b")` via `scripts51/common51.py::voynich()`.
- **Lines and eligibility**: exactly round 47 (`scripts47/common47.py::line_table`): paragraph text, at least 3 words, not the paragraph's last line, no `@` unit in the last word. **Class G** = last unit of the last word is m or g.
- **Line boxes**: the round-22 manifest used by round 47 (`results22/work/voynich_manifest.json`, 90 pages), read through `scripts47/471_lineend.py::image_lines` unchanged (page right edge E = 90th percentile of x1; glyph width w = box width / (units + spaces); lines indented more than 3 glyph widths dropped, as round 47).
- **Quire halves**: round 53 (`scripts53/common53.py::half_pages`, FIT quires D E G N O S T, EVAL A B C F H I J M Q).
- **Cells**: section x Currier of the line's last token (reported, page fixed effects already hold section, Currier and hand fixed).

## Room measures and the gradient statistic

Two room measures, each turned into **tightness thirds within the page**: on each page the eligible lines are ranked by tightness and cut into thirds by rank (t = floor(3 x rank / n_page), 0 = most room, 2 = least room; ties broken by line order). Pages with fewer than 3 eligible lines are dropped.

- **R_img (image, 90 pages)**: tightness = minus the gap after the last word, gap = max(0, E - x1) / w (round 47 A1 `gap`).
- **R_txt (text, all pages)**: tightness = pre = length of the line before its last word (units + spaces) / the page median line length (round 47 A2 `pre`).

**Statistic.** Within-page trend T = sum over lines of (y_i - mean y on the page) x t_i, y_i = 1 if the line is in the tested class. Null: y permuted among the eligible lines of the same page, 5,000 permutations (own-shuffle null; mean, sd, z, ratio obs/null-sd reported). One-sided p = (#null >= T + 1) / (N + 1); space predicts T > 0. **Effect size**: odds ratio per third from a logistic regression of y on t with page fixed effects (Newton; pages where y is constant drop out), 95% CI from 1,000 page-bootstrap resamples. P(class) by third is reported as a description, with a monotonicity flag (third 0 < third 1 < third 2).

**Primary family (Holm over 2, one-sided alpha 0.05):**
- H1: R_img, G vs all other eligible lines.
- H2: R_txt, G vs all other eligible lines.

**Secondary family (Holm over 4):** G vs O (round 47's contrast, -y lines out) on R_img and on R_txt; R_img with the local edge (`gap_loc`); R_img with the room before the last word (`room_before`). Per cell (section x Currier, at least 150 eligible lines): OR per third on R_txt, descriptive only.

## Controls (all on the same statistic and the same code)

**PC-plant (power, planted on the real room data).** Keep the real tightness thirds and pages; replace the labels with draws from P(G) = logistic(a + beta t) with a set so the overall G share equals Voynich's and beta = ln 1.5 (and, reported, ln 1.3). 200 plants, 1,000 permutations each. Detection = one-sided p < 0.05. Required: detection at OR 1.5 >= 80% on R_txt. R_img power is reported (it is expected to be lower; if it is below 80%, H1 cannot carry a "flat" conclusion on its own).

**PC-Latin (positive: margin abbreviation at Voynich widths).** Bede (`lib10.load_full_text("latin_bede")`, words in order from a seeded random offset) laid out page by page onto the Voynich page and line structure: each Voynich page gets as many lines as it has paragraph-text lines, one paragraph per page. Line capacity in Voynich units: on the 90 boxed pages, line k of the page has capacity (E - x0_k) / w_page (w_page = median glyph width of the page's boxed lines; lines beyond the boxed count reuse the last capacity); on other pages, capacity = 90th percentile of the page's eligible-line lengths (units + spaces). Capacity is converted to letters by kappa = (mean Bede word length + 1) / (mean Voynich word length in units + 1), and each line gets a scribe jitter N(0, 1) letter. Rule S+: when the next word does not fit, the word has at least 4 letters and the room r (letters, after a space) is at least 3, with probability p the word is written as its first k = min(len - 1, r - 1) letters plus a suspension mark `~` (counted as one letter) and the line ends; otherwise the word wraps. p is calibrated (bisection, seeds 7300-7304) so the share of eligible lines ending in `~` equals Voynich's overall G share. Class = last word ends in `~`. 30 evaluation seeds (7310-7339). Gradient measured exactly as for Voynich: R_img = minus (capacity - used) on the 90 boxed pages, R_txt = pre on all pages. **Pass: one-sided p < 0.05 in at least 90% of seeds on both measures.**

**NC-marker (negative: fixed-marker generator).** The same Bede layout with plain wrapping (no abbreviation); each eligible line's last word is put in the class with probability q = Voynich's G share, independent of room, its length unchanged. 30 seeds (7310-7339). **Pass: |z| < 2 in at least 90% of seeds on both measures, mean z within +-1.**

**The five standard controls (R_txt only; none has line boxes).** On the Voynich skeleton (`common51.control`): Bede, Dante, substitution-encrypted Bede, Timm fake (30 seeds, `C36.timm_tokens(voy, seed)`, seeds 7400-7429), shuffled Voynich (within page, 30 seeds 7500-7529). Class: m/g for Timm and shuffled Voynich; for the three letter texts, the single final letter whose eligible-line-final share is closest to Voynich's G share (chosen on the share alone, before the trend is computed). None has a space rule, so each is expected flat. **Pass: |z| < 2 for the single corpora; at least 90% of seeds with |z| < 2 for Timm and shuffled.**

If PC-Latin, NC-marker or PC-plant (R_txt) fails, the Voynich verdict is labelled "not certified". A failing standard control is named and its measure is not used for a "flat" conclusion.

## Reflow simulation of the Voynich text (test ii)

**Base text.** Each page's paragraph text in reading order, paragraph by paragraph. Every observed line-final m/g word X+m or X+g is first written back as a full form X + tail, tail = the last 2 units of a mid-line non-G word drawn at random from the whole corpus (its last unit if it has fewer than 3 units). Mid-line m/g words are kept as they are.

**Layout.** Each paragraph is re-wrapped from scratch onto its page's line capacities (as in PC-Latin, in Voynich units, jitter N(0, 1) unit per line; a paragraph continues on the next capacity of the page). Eligible lines, G, pre and gap are then measured on the new layout exactly as for Voynich (gap = capacity - used, on all pages).

**Models** (calibration seeds 7300-7304, evaluation seeds 7310-7339):
- **S+ strict space rule (reflowing scribe):** at a wrap point, if the next word has at least 2 units and a suspension fits, with probability p the word is written as its first k units + m (largest k with 1 <= k <= len - 1, len - k <= 3 and k + 1 units plus a space within the room) and the line ends; otherwise it wraps. p calibrated so the overall eligible G share equals Voynich's (if p = 1 cannot reach it, p = 1 is used and the shortfall is reported).
- **S~ weak space rule:** plain reflow, then the last word of each line is put in G (length unchanged) with probability logistic(a + ln(1.5) t), t = the line's tightness third on R_txt, a calibrated to the overall share. This is the review's expected space effect (OR 1.5 per third).
- **PM fixed marker:** plain reflow, then the last word is put in G with probability q (one global rate, length unchanged).
- **PMc cell marker (reference only):** as PM with q per section x Currier cell equal to the observed cell rate. It reproduces cell rates by construction; it shows how much of the half split section rates alone explain.

**Outcomes** (each model: mean and sd over 30 seeds; Voynich: value and page-bootstrap sd, 1,000 resamples):
- O1 overall G share (calibration check).
- O2 G share on FIT, on EVAL, and the difference FIT - EVAL.
- O3 page dispersion: Pearson chi-square / df of page G counts against the overall share, pages with at least 5 eligible lines.
- O4 RMS difference of cell G shares from Voynich's (cells with at least 150 eligible lines).
- O5 OR per third and z on R_txt (and on gap) in the simulated layout.
- O6 X1 fullness gap pre(G) - pre(all others).

A model **reproduces** an outcome if |Voynich - model mean| <= 2 sqrt(sd_model^2 + sd_Voynich^2). The S+ model on Voynich text must itself show a gradient (one-sided p < 0.05 on R_txt in at least 90% of seeds); if not, the reflow instrument has failed and test ii is reported as uninformative.

## Decision rule

- **Space-driven (round 47 headline falsified):** H1 or H2 Holm-significant, the OR per third of that measure >= 1.3, and S+ or S~ reproduces both O2 (FIT - EVAL) and O3.
- **Weak room component, class not space-driven (headline qualified):** H1 or H2 Holm-significant, but OR < 1.3 or no space model reproduces O2 and O3.
- **Fixed marker survives:** neither H1 nor H2 Holm-significant, the upper 95% CI of the R_txt OR per third is below 1.3, and PC-plant power at OR 1.5 on R_txt is at least 80%.
- **Undecided:** anything else (for example both null but the CI reaches 1.3).

Seeds: 30 per seeded condition; permutations 5,000 (Voynich and single controls), 1,000 (planted and seeded controls). Threads <= 3, CPU only.

## Outputs

`scripts73/731_gradient.py` (Voynich H1/H2, secondary, cells, PC-plant), `scripts73/732_controls.py` (PC-Latin, NC-marker, five standard controls), `scripts73/733_reflow.py` (S+, S~, PM, PMc, O1-O6), `scripts73/734_verdict.py` (Holm, verdict, figure). Results in `results73/` (`gradient.json`, `controls.json`, `reflow.json`, `verdict.json`, `tables.md`, `gradient.png`). Report: `scripts73/REPORT73_ROOM_GRADIENT.md`.
