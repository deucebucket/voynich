> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 132: Bath Paint — Painting Campaign vs Content (Pool Colour ICC by Bifolium, `#294`)

- **Issue**: `source issue #294` (Review 1, Proposal 7; follows Round 66)
- **Date**: 2026-11-24
- **Scope**: Purely physical, codicological, and colorimetric measurement. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive (`PC-BIFOL-OFFSET`: per-bifolium hue/chroma offset of `1.0 × within-page SD` planted onto leaf-permuted pools) and negative (`NC-PERM-LEAF`: random leaf pairings within Quire M) controls (`scripts132/1321_controls_pilot.py`) are executed and audited BEFORE computing real Voynich bifolium ICCs (`scripts132/1322_run_voynich.py`).

---

## 1. Motivation & Codicology (Quire M, `f75r–f84v`)

Round 66 (`results66/figures.json`) measured water colour (`hue`, `chroma`, `darkness`, `blue_share`) across `204` bathing figures in `69` distinct `(page, node)` pools across all `19` illustrated pages of Quire M (`f75r–f84v`, excluding text-only `f76r`), finding a within-page chroma-vs-height gradient. Review 1 (`#294`) asks whether water colour reflects a **painter's campaign** (conjoint leaves of a bifolium painted in one sitting from the same pigment batch) vs **page/content variation** (pools on conjoint leaves no more alike than pools on other leaves of the quire once hops/height are matched).

Authoritative Quire M codicology (`results42/codicology.json`, `5` nested bifolia, `10` leaves):
- **Bifolium 1**: `f75 (r, v)` ↔ `f84 (r, v)` — outer sheet-side `{f75r, f84v}`, inner `{f75v, f84r}`
- **Bifolium 2**: `f76 (v)` ↔ `f83 (r, v)` — outer `{f83v}`, inner `{f76v, f83r}`
- **Bifolium 3**: `f77 (r, v)` ↔ `f82 (r, v)` — outer `{f77r, f82v}`, inner `{f77v, f82r}`
- **Bifolium 4**: `f78 (r, v)` ↔ `f81 (r, v)` — outer `{f78r, f81v}`, inner `{f78v, f81r}`
- **Bifolium 5**: `f79 (r, v)` ↔ `f80 (r, v)` — outer `{f79r, f80v}`, inner `{f79v, f80r}` (also center spread)

---

## 2. Unit of Analysis, Metrics & Exact Leaf-Pairing Null

- **Unit**: Each distinct `(page, node)` pool (`N = 69`), aggregated by median `hue`, `chroma`, `darkness`, `blue_share`, `hops`, and `height` across its measured figures (verifying no hue wraparound at `0°/360°`).
- **Primary metrics** (evaluated on **`hue`** and **`chroma`**, plus secondary `darkness` and `blue_share`):
  1. **`ICC_bifol_pool`**: One-way random-effects `ICC(1)` of pool colour grouped by bifolium (`5` bifolia, `69` pools), BOTH raw and **hop+height-residualized** (`ICC_bifol_pool_res`, OLS-regressing out `hops` and `height` per `#294`).
  2. **`ICC_bifol_leaf`**: One-way `ICC(1)` on the **`10` leaf-level mean colours** (`5` conjugate leaf pairs, `df_between = 4, df_within = 5`), which completely removes within-page/within-leaf autocorrelation!
  3. **`D_conj` (Cross-leaf conjugate contrast)**: Mean absolute colour difference between pools on **non-conjoint leaves** minus mean absolute colour difference between pools on **conjoint opposite leaves** of the same bifolium (strictly cross-leaf pairs: `f75* ↔ f84*`, etc., excluding same-leaf pairs!).
- **Exact Whole-Leaf Permutation Null (`945` exact pairings!)**:
  - There are exactly `9!! = 9 × 7 × 5 × 3 × 1 = 945` ways to partition the `10` leaves of Quire M into `5` unordered pairs (pseudo-bifolia).
  - Evaluating `ICC_bifol_pool`, `ICC_bifol_leaf`, and `D_conj` across ALL `945` exact leaf pairings preserves 100% of within-page and within-leaf variance (scan illumination, same-page paint batch) while isolating genuine **conjoint-leaf bifolium clustering** with zero Monte Carlo error!
- **Secondary geometric diagnostics** (clearly labelled secondary):
  - **Unfolded bifolium sheet-side** (`{f75r, f84v}`, `{f75v, f84r}`, etc. — 9 cross-leaf sheet-side pairs) vs random cross-leaf page pairings.
  - **Open facing spread** (`{f76v, f77r}`, `{f77v, f78r}`, ..., `{f83v, f84r}` — 8 facing spreads).
  - **Within-page (`ICC_page`) & within-leaf (`ICC_leaf`) clustering** (does colour cluster per page/leaf even if NOT across conjugate bifolia?).
  - **Round-66 chroma/hue vs height robustness**: Does adding bifolium fixed effects (or page fixed effects) attenuate the Round-66 chroma-vs-height / hue-vs-height relationship?

---

## 3. Blind Controls & Gates (Piloted Before Voynich)

| Control | Setup | Gate |
|---|---|---|
| **`PC-BIFOL-1SD`** | `50` seeds: take a random leaf pairing (breaking true bifolia), plant a per-bifolium Gaussian offset with `SD = 1.0 × within-page SD` (and also `1.0 × leaf SD`) onto `hue` and `chroma` | Power `>= 0.80` on `ICC_bifol_pool` / `D_conj` (exact 945-pairing null, `p < 0.05`) at the `#294`-predicted effect (`ICC >= 0.4` regime); explicitly report exact power at `1.0 × within-page SD` vs `1.0 × leaf SD`! |
| **`NC-PERM-LEAF`** | `200` random draws from the `945` exact leaf pairings | FPR at `alpha = 0.05` `<= 0.08` across all primary metrics (`ICC_bifol_pool`, `ICC_bifol_leaf`, `D_conj`). |

---

## 4. Preregistered Decision Rule

| Verdict | Criteria (Holm-corrected across primary `hue` and `chroma` on exact 945-pairing null) |
|---|---|
| **`PAINTING_CAMPAIGN_BIFOLIUM`** | `ICC_bifol_pool` (and `ICC_bifol_pool_res`) `>= 0.30` AND `p_holm < 0.05` on the exact 945-pairing leaf null (supported by positive `ICC_bifol_leaf` / `D_conj`). |
| **`CONTENT_OR_PAGE_LOCAL (NO_BIFOLIUM_CAMPAIGN)`** | Neither `hue` nor `chroma` reaches `p_holm < 0.05` under the exact 945-pairing leaf null (conjoint leaves no more alike than non-conjoint leaves in Quire M). |
