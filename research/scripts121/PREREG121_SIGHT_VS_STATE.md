# Preregistration — Round 121: Sight vs. State — C11 Line-to-Line Coupling Across Facing Pages, Page Turns, and Conjugate Leaves (`#378`)

- **Date:** 2026-11-24
- **Source proposal:** GitHub Issue `#378` (Review 3 Proposal 9, `review/REVIEW_80_94.md` Section 5).
- **Strict scope:** Purely distributional / codicological measurements on corpus `10b` (`voynich_running`, `206` codicology-matched pages, `4,130` lines) and ZL codicology (`results42/codicology.json`). Zero decipherment claims, zero assigned meanings, zero translations.

## 1. Scientific Question & Competing Predictions
Rounds 80 and 82 established **C11**: adjacent lines within a Voynich page share exact words and one-edit word variants (`ED1` + `EXACT` non-stop interior/all types) strongly above a position-stratified line-permutation null (`ratio ≈ 1.19, z ≈ +12`), with no copy direction and equal strength across paragraph breaks.

Round 121 tests whether C11 crosses page boundaries and *which* physical boundaries it crosses:
- **Sight / Visual Copying (`SIGHT`):** Coupling persists across **(a) Facing Openings** (`fNv → f(N+1)r`, both pages simultaneously visible on the open spread — tested both at the reading junction `last k → first k` and horizontally at matched line positions), and drops to null across **(b) Page Turns** (`fNr → fNv`, where the recto is flipped out of sight).
- **Continuous Writer / Generator State (`STATE`):** Coupling persists across **(b) Page Turns** (`fNr → fNv`) in writing order at least as strongly as across **(a) Facing Openings**, and does not appear across non-adjacent **(c) Conjugate Leaves**.
- **Bifolium-Wise Unfolded Writing (`BIFOLIUM`):** Coupling appears across non-adjacent **(c) Conjugate Flat-Sheet Pairs** (same bifolium & same parchment sheet face: `leaf1_r ↔ leaf2_v` and non-adjacent `leaf1_v ↔ leaf2_r`).
- **Page-Local Process (`PAGE_LOCAL`):** Coupling is strictly confined within each page; `(a)`, `(b)`, `(c)`, and `(d)` are all null once `(quire, hand, currier)` strata are controlled.

## 2. Exact Junction Sets & Confound Control
Codicology audit of corpus `10b` (`206` matched pages; `fRos` excluded) revealed a critical confound: **`92/92` (`100%`)** of within-quire page turns share `(hand, currier)`, whereas only **`56/77` (`72.7%`)** of within-quire facing openings share `(hand, currier)` due to mixed quires (`D, E, F, G, H, Q`).

Therefore, our **Primary Confound-Controlled Analysis** restricts all junction sets and permutations strictly to **within `(quire, hand, currier)` strata** (requiring strata with `>= 3` pages so non-trivial page permutations exist; we also report raw within-quire results as a secondary diagnostic):
- **(a) Facing openings (`facing_end_start`):** last $k$ lines of `fNv` paired against first $k$ lines of `f(N+1)r` (same folio sequence, same `(quire, hand, currier)`).
- **(a_horiz) Facing horizontal glance (`facing_same_pos`):** matched relative line indices $(i \leftrightarrow i')$ across `fNv` and `f(N+1)r`.
- **(b) Page turns (`turn_end_start`):** last $k$ lines of `fNr` paired against first $k$ lines of `fNv` (same leaf, same `(quire, hand, currier)`).
- **(c) Conjugate flat-sheet pairs (`conj_nonadj_end_start` & `conj_nonadj_whole`):** non-adjacent conjugate pages sharing the same `(quire, bifolium)` and flat parchment face (`leaf1_r ↔ leaf2_v`, plus non-adjacent `leaf1_v ↔ leaf2_r`, strictly excluding center-of-quire facing openings so `(c)` is disjoint from `(a)`).
- **(d) Same-position next page (`next_same_pos`):** matched relative line indices between consecutive pages `(p, p+1)` in manuscript order, reported pooled and split by facing vs. turn.

Each boundary junction is evaluated at **$k \in \{1, 2, 3\}$** (with **$k = 2$** preregistered as primary because Round 82 shows C11 decays smoothly over lags 1–3, giving $k^2 = 4$ cross-boundary line pairs per junction for higher statistical power, while $k = 1$ and $k = 3$ are reported alongside).

## 3. Coupling Metrics & Stratum-Matched Permutation Null
Using Round 82's exact non-stop word definitions (`common82.Line`, `ed1`, top-20 corpus stoplist excluded):
- **Primary metric — Length-Normalized C11 Coupling Rate (`C11_rate = (ED1 + EXACT) / (|la.nst| · |lb.nst|)`):** probability that a non-stop word type on line A equals or is 1-edit from a non-stop word type on line B. *(Control-pilot calibration note, recorded before any Voynich run: the initial pilot on `neg_line_indep` caught a line-length bias in raw unnormalized counts — `turns mean_ratio = 1.047, FPR = 0.167`, `facing_bx = 0.879` — because recto/verso top and bottom lines differ in word count. Normalizing per non-stop type pair `|la.nst| · |lb.nst|` eliminates line-length confounding completely.)*
- **Component metrics (reported for decomposition):** `ED1_rate` alone and `EXACT_rate` alone, plus whole-page `C11_rate` overlap as a **page-level topic/vocabulary baseline** (distinguishing local boundary carry-over from smooth page-to-page topic drift!).
- **Boundary-Excess Control (Local Junction vs. Whole-Page Baseline):** To distinguish genuine *line-to-line boundary carry-over* (`last k → first k`) from smooth *page-level vocabulary similarity* (production-session drift across whole pages), we also compute **Boundary Excess** = `C11(last k of A, first k of B) - C11(first k of A, last k of B)` (the exact same pair of pages `A, B`, contrasting the touching ends against the far ends! Page-level topic/scribe similarity cancels identically to `0`, whereas true sequential line-to-line carry-over is strictly positive!).
- **Null:** **`2,000` within-stratum page permutations** (`(quire, hand, currier)`), shuffling page identities inside each stratum so the exact marginal line-length, vocabulary, and quire/hand/Currier distributions are preserved. Ratio = `obs / null_mean`, `z = (obs - null_mean) / null_sd`, one-sided `p = (1 + #{null >= obs}) / (N_perm + 1)`.
- **Multiple testing:** Holm-Bonferroni across the 4 primary junction hypotheses `(a) facing`, `(b) turn`, `(c) conjugate`, `(d) same-pos` at primary $k = 2$ ($\alpha = 0.05$).

## 4. Mandatory Controls & Power Gate (Run BEFORE Any Voynich Numbers)
Fixed RNG seed `12101`. Before computing any Voynich test statistic, pilot **30 synthetic realizations** of each control on the exact Voynich `(quire, hand, currier, page, line-length)` skeleton:
1. **Positive Control P1 (`cross_page_gsc3_seq`):** Cross-page `gsc3`-style local copying where each line draws from the previous 3 lines continuously across ALL sequential page breaks (both facing and turns) at Voynich's calibrated coupling strength (`ratio ≈ 1.19` within-page).
   - *Gate:* Power (`p < 0.05`) `>= 0.80` on `(b) turn_end_start` and/or pooled sequential junctions; Boundary Excess > 0.
2. **Positive Control P2 (`sight_only_facing`):** Sight-only copying where cross-page copying occurs ONLY across `(a) facing openings` (never across turns or non-adjacent conjugates).
   - *Gate:* Detects `(a)` (`power >= 0.80`) AND does NOT trigger `(b)` or `(c)` (`FPR <= 0.10`), cleanly separating `facing > turn`.
3. **Positive Control P3 (`state_only_turn` / `cross_page_drift`):** (i) Cross-page sequential state-carry across turns + (ii) Round-82 continuous Gaussian vocabulary drift (`sigma = 0.15` across pages within quire) demonstrating that whole-page drift elevates BOTH touching ends and far ends, whereas Boundary Excess separates local carry-over from whole-page drift!
4. **Positive Control P4 (`bifolium_conjugate`):** Planted bifolium-wise copying across `(c) non-adjacent conjugate leaves`.
   - *Gate:* Detects `(c)` (`power >= 0.80`), does NOT trigger `(a)` or `(b)` (`FPR <= 0.10`).
5. **Negative Controls N1 (`page_shuffled_voynich`) & N2 (`line_independent_gen`):**
   - *Gate:* False-positive rate at `p < 0.05` `<= 0.10` across all 4 junction types `(a), (b), (c), (d)`.

**Strict Rule:** If any positive control has power `< 0.80` at a given junction (e.g., if `n = 56` facing openings only achieves 60% power for a `1.19` ratio), that exact achieved power MUST be reported upfront and any Voynich null on an underpowered arm is graded **inconclusive / bounded by minimum detectable ratio (MDR)** rather than overclaimed as proof of zero effect.
