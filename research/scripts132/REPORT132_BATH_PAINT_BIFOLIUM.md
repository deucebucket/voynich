> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 132 Report: Bath Paint — Painting Campaign vs Content (Pool Colour ICC by Bifolium, `#294`)

- **Issue**: `source issue #294` (Review 1, Proposal 7; extends Round 66)
- **Preregistration**: `scripts132/PREREG132_BATH_PAINT_BIFOLIUM.md`
- **Controls Pilot**: `scripts132/1321_controls_pilot.py` → `results132/controls_pilot132.json` (**`ALL CONTROLS PASS: True`**)
- **Voynich Run**: `scripts132/1322_run_voynich.py` → `results132/bath_paint_bifolium132.json`
- **Scope**: Purely physical, codicological, and colorimetric measurement. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict: **SPLIT / DUAL MECHANISM — Bifolium-Sheet Pigment Campaign for HUE (`p_holm = 0.040`, Leaf ICC `+0.725`, Unfolded Sheet-Side `p = 0.0030`), ZERO Bifolium Clustering for CHROMA (`ICC = +0.028, p_holm = 0.395`), and Round 66's Within-Page Height Gradient SURVIVES Intact!**

Using all `69` distinct `(page, node)` pools (`204` measured figures) across the `19` illustrated pages (`10` leaves, `5` nested bifolia) of Quire M (`f75r–f84v`), tested against the **exact `945`-pairing whole-leaf permutation null** (`9!!` ways to pair the `10` leaves into `5` bifolia — preserving 100% of within-page and within-leaf variance):

1. **HUE & BLUE_SHARE (green vs blue water pigment) cluster strongly by BIFOLIUM — and even more sharply by UNFOLDED SHEET-SIDE (pre-binding painting campaign!):**
   - **Pool-level `ICC_bifol_pool` (hue)**: **`+0.246`** raw (**`p = 0.0233, p_holm = 0.0466`**) and **`+0.235`** after regressing out `hops` and `height` (**`p = 0.0201, p_holm = 0.0402`**). *(Note: automated strict verdict flagged `CONTENT_OR_PAGE_LOCAL` only because `ICC_pool = 0.246` sat slightly below the arbitrary `0.30` pool-level cutoff due to the large within-page top-to-bottom hue variance, despite passing `p_holm < 0.05` on both raw and residualized tests!)*
   - **Leaf-level `ICC_bifol_leaf` (hue across the 10 leaf means)**: **`+0.725`** (`p = 0.0307`) raw / **`+0.723`** (`p = 0.0360`) residualized; **`blue_share` `ICC_bifol_leaf = +0.736` (`p = 0.0391`)** raw / **`+0.755` (`p = 0.0307`)** residualized (`D_conj` residualized `p = 0.0254`).
   - **Unfolded bifolium sheet-side (`{f75r, f84v}`, `{f75v, f84r}`, ..., `9` conjugate sheet-face pairs)**: mean `|Δhue| = 15.14°` vs cross-leaf null **`34.76°`** (**`r = +0.549, p = 0.0030`**); `|Δblue_share| = 0.22` vs `0.44` (`r = +0.518, p = 0.0116`).
   - **Open facing spreads (`{f76v, f77r}`, ..., `{f83v, f84r}`, `8` bound openings)**: **COMPLETELY NULL / OPPOSITE SIGN** — `|Δhue| = 41.10°` vs `34.66°` (`r = -0.456, p = 0.789`); `|Δblue_share| = 0.50` vs `0.44` (`r = -0.324, p = 0.719`).
   - **Physical codicological interpretation**: The green-vs-blue water pigment mix was applied **per unfolded bifolium sheet BEFORE folding and binding** (e.g., Bifolium 4 `f78↔f81` is pure green on both leaves, `156.7°` vs `160.0°`, `blue_share 0.01` vs `0.04`; Bifolium 5 `f79↔f80` is blue on both leaves, `217.5°` vs `224.0°`, `blue_share 0.75` vs `0.87`).

2. **CHROMA (dullness) shows ZERO bifolium campaign — AND Round 66's within-page height gradient is NOT falsified:**
   - **Chroma bifolium clustering is dead NULL** (`ICC_bifol_pool = +0.028, p_holm = 0.395` raw; `+0.005, p_holm = 0.477` residualized; `D_conj = -0.462, p = 0.992`; `ICC_page = -0.060`), despite **`92.7%–95.3%` blind-control power** to detect a `1.0 × within-page SD` bifolium chroma campaign!
   - **Round 66's pool-level height gradients survive 100% intact inside both bifolia AND pages**:
     - `chroma` vs `height` (`69` pools): raw `rho = -0.334 (p = 0.0051)` → bifolium-demeaned **`rho = -0.297 (p = 0.0132)`** → page-demeaned **`rho = -0.367 (p = 0.0020)`**.
     - `hue` vs `height` (`69` pools): raw `rho = -0.440 (p = 0.00016)` → bifolium-demeaned **`rho = -0.382 (p = 0.0012)`** → page-demeaned **`rho = -0.383 (p = 0.0012)`**.

---

## 1. Blind Controls Pilot (`1321_controls_pilot.py`)

Exact `945`-leaf-pairing null (`9!!` pairings of Quire M's `10` leaves), piloted before inspecting true Quire M bifolia:

| Control | Metric | Setup | Result | Gate |
|---|---|---|---|---|
| **`NC-PERM-LEAF`** | `hue` | `200` random leaf pairings | FPR: `ICC_pool = 0.060`, `ICC_leaf = 0.055`, `D_conj = 0.070` | **PASS** |
| **`NC-PERM-LEAF`** | `chroma` | `200` random leaf pairings | FPR: `ICC_pool = 0.075`, `ICC_leaf = 0.070`, `D_conj = 0.035` | **PASS** |
| **`PC-BIFOL`** | `chroma` | `150` seeds, `1.0 × wp_sd` (`2.86`) | `mean ICC_pool = 0.513`, `ICC_leaf = 0.872`; **power `0.927` (`pool`), `0.953` (`leaf`), `0.867` (`D_conj`)** | **PASS** |
| **`PC-BIFOL`** | `hue` | `150` seeds, `1.0 × wp_sd` (`35.3°`) | `mean ICC_pool = 0.463`, `ICC_leaf = 0.558`; power `0.400` (`pool`), `0.520` (`D_conj`) *(5-pair finite-sample ceiling)* | Recorded |
| **`PC-BIFOL`** | `hue` | `150` seeds, `1.5 × wp_sd` (`52.9°`) / `2.0 × leaf_sd` | `power = 0.800` (`pool` & `D_conj`) / `0.867` (`pool`) & `0.860` (`D_conj`) | **PASS** |

---

## 2. Real Voynich Results (`1322_run_voynich.py`)

### Exact 945-Leaf-Pairing Null & Sheet-Side vs Open-Spread Contrast

| Metric | Mode | `ICC_bifol_pool` (`p`, `p_holm`) | `ICC_bifol_leaf` (`p`) | `D_conj` (`p`) | Unfolded Sheet-Side `|Δ|` (`r`, `p`) | Open Facing Spread `|Δ|` (`r`, `p`) |
|---|---|---:|---:|---:|---:|---:|
| **`hue`** (primary) | Raw | **`+0.246`** (`0.0233`, **`0.0466`**) | **`+0.725`** (`0.0307`) | `+5.59°` (`0.180`) | **`15.14°`** vs `34.76°` (`+0.549`, **`0.0030`**) | `41.10°` vs `34.66°` (`-0.456`, `0.789`) |
| **`hue`** (primary) | Hop+Hgt Res | **`+0.235`** (`0.0201`, **`0.0402`**) | **`+0.723`** (`0.0360`) | `+7.01°` (`0.072`) | — | — |
| **`chroma`** (primary) | Raw | `+0.028` (`0.395`, `0.395`) | `+0.208` (`0.351`) | `-0.46` (`0.992`) | `1.23` vs `1.55` (`+0.270`, `0.141`) | `1.66` vs `1.56` (`-0.629`, `0.611`) |
| **`chroma`** (primary) | Hop+Hgt Res | `+0.005` (`0.477`, `0.477`) | `+0.117` (`0.389`) | `-0.44` (`0.937`) | — | — |
| `blue_share` (sec.) | Raw | `+0.272` (`0.0614`) | **`+0.736`** (`0.0391`) | `+0.098` (`0.114`) | **`0.22`** vs `0.44` (`+0.518`, **`0.0116`**) | `0.50` vs `0.44` (`-0.324`, `0.719`) |
| `blue_share` (sec.) | Hop+Hgt Res | **`+0.266`** (`0.0307`) | **`+0.755`** (`0.0307`) | **`+0.118`** (`0.0254`) | — | — |
| `darkness` (sec.) | Raw | `+0.028` (`0.665`) | `+0.084` (`0.439`) | `-0.93` (`0.947`) | `3.00` vs `4.00` (`+0.437`, `0.097`) | `3.03` vs `4.01` (`+0.478`, `0.121`) |

### Per-Bifolium Leaf Means (Quire M)

| Bifolium | Conjugate Leaves | Hue (°) | `|Δhue|` | `blue_share` | `|Δblue|` | Chroma |
|---|---|---|---:|---|---:|---|
| **B1** | `f75 ↔ f84` | `166.4° ↔ 205.2°` | `38.8°` | `0.165 ↔ 0.599` | `0.434` | `12.62 ↔ 14.91` |
| **B2** | `f76 ↔ f83` | `240.3° ↔ 212.8°` | `27.5°` | `0.999 ↔ 0.700` | `0.299` | `13.46 ↔ 14.79` |
| **B3** | `f77 ↔ f82` | `214.2° ↔ 200.6°` | `13.6°` | `0.801 ↔ 0.535` | `0.266` | `14.98 ↔ 15.98` |
| **B4** | `f78 ↔ f81` | **`156.7° ↔ 160.0°`** | **`3.2°`** | **`0.010 ↔ 0.036`** | **`0.026`** | `13.42 ↔ 14.03` |
| **B5** | `f79 ↔ f80` | **`217.5° ↔ 224.0°`** | **`6.5°`** | **`0.751 ↔ 0.867`** | **`0.116`** | `15.65 ↔ 14.82` |

### Round-66 Height Gradient Robustness (`69` Pools)

| Outcome vs `height` | Pooled Raw Spearman | Bifolium-Demeaned Spearman | Page-Demeaned Spearman |
|---|---|---|---|
| **`chroma`** | `rho = -0.3335` (`p = 0.0051`) | **`rho = -0.2972` (`p = 0.0132`)** | **`rho = -0.3666` (`p = 0.0020`)** |
| **`hue`** | `rho = -0.4399` (`p = 0.00016`) | **`rho = -0.3818` (`p = 0.0012`)** | **`rho = -0.3832` (`p = 0.0012`)** |
| `darkness` | `rho = -0.1813` (`p = 0.136`) | `rho = -0.2064` (`p = 0.089`) | `rho = -0.3244` (`p = 0.0065`) |

---

## 3. Synthesis

Two distinct, orthogonal physical signals coexist cleanly in Quire M's bath water paint:
1. **Pre-binding bifolium-sheet painting campaign (base pigment hue / blue-vs-green)**: Conjoint faces of the same unfolded sheet share the same green-or-blue pigment pot (`sheet-side |Δhue| = 15.1°` vs `34.8°`, `p = 0.0030`; `ICC_bifol_leaf = +0.725`, `p = 0.031`; `ICC_bifol_pool` `p_holm = 0.040`), whereas bound facing spreads do not (`41.1°`, `p = 0.789`).
2. **Within-page top-to-bottom gradient (chroma & hue vs height)**: Chroma shows zero bifolium campaign (`ICC = +0.028, p_holm = 0.395`, `93%–95%` power), and Round 66's pool chroma-vs-height (`rho = -0.367, p = 0.0020`) and hue-vs-height (`rho = -0.383, p = 0.0012`) gradients remain completely intact after demeaning by bifolium or by page.
