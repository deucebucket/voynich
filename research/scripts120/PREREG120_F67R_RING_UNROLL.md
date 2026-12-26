> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration — Round 120: Wave-3 Proposal E (`f67r2` Outer Tick-Border Census & `f67r1` Concentric Ring Unrolling)

- **Date:** 2026-11-24
- **Source proposal:** `PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx` (Proposal E) + `unroll_ring.py` (from the project dossier).
- **Strict scope:** Purely physical, geometric, and distributional measurements on Beinecke high-resolution RGB scans (`0121-f67r.jpg`) and ZL EVA transcriptions. Zero decipherment claims, zero assigned meanings, zero translations.

## 1. Physical Folio Verification
Visual inspection of the high-resolution Beinecke bifolio scan `0121-f67r.jpg` (`4972 × 3738` px) establishes that:
- **`f67r2`** (right panel of `0121-f67r.jpg`) carries the outer perimeter border of alternating vertical tick-bar clusters (`|||||`), dot clusters (`:`, `::`, `:::`), and chevron/hatch spans (`<<<<`), immediately outside **12 red-ink outer labels** (`f67r2:1–12`), **12 inner radial sectors**, and **12 alternating red/yellow crescent moons**.
- **`f67r1`** (left panel of `0121-f67r.jpg`) carries **3 concentric text rings** (`f67r1:5–7`, 37 / 41 / 31 words), **12 inner radial sectors** with 12 radial labels (`f67r1:8–19`), and a single plain drawn circular outline with **no** tick-border.

Round 120 therefore executes Proposal E's full outer tick-border census and alignment battery on **`f67r2`** (where the border physically exists) and also unrolls **`f67r1`** with `unroll_ring.py` to test radial-spoke vs. concentric-ring word-gap alignment and document the panel distinction.

## 2. Geometry, Masking & Feature Extraction
1. **Unrolling (`unroll_ring.py`):** Polar-to-Cartesian unwrap of `f67r2` and `f67r1` from optimized concentric-ring centers `(cx, cy)` starting at 12 o'clock (`start_deg = -90.0`, clockwise). For `f67r2`'s outer border (`r ≈ 1140–1215` px), fit a low-order harmonic radial centerline $r(\theta) = r_0 + a_1\cos\theta + b_1\sin\theta + a_2\cos 2\theta + b_2\sin 2\theta$ to follow vellum warp/ellipticity cleanly.
2. **Edge-clipping mask:** Explicitly detect and mask dark page-border / gutter angles on `f67r2` where the outer border touches the black scan background (around the top-right `~75°–105°` and bottom-left `~255°–285°` edges) so missing parchment is never miscounted as empty spacing or ticks. Report exact visible angular coverage (`visible_deg / 360°`).
3. **Border elements (visually audited on rendered annotated strips):**
   - **Individual vertical/radial ticks (`|`)** detected via vertical-gradient/column-projection ink peaks inside the tracked border band (excluding dot-only gaps and chevron spans).
   - **Motif segments:** contiguous angular intervals classified into `tick_cluster` (runs of vertical bars), `dot_sep` (small circular/paired/quad dot clusters separating bars), and `chevron_hatch` (dense diagonal/chevron hatching `<<<<`).
   - **12 inner radial spokes** ($\alpha_1, \dots, \alpha_{12}$) detected directly from vertical ink projections in the sector band `r ∈ [760, 1000]`.
   - **12 red-ink outer labels** ($\lambda_1, \dots, \lambda_{12}$, angular start/center/end) segmented directly in CIELAB `a*` (red-ink channel) in `r ∈ [1040, 1135]`.

## 3. Preregistered Tests, Nulls & Decision Rules
All tests use fixed RNG seed `12001`, `10,000` permutations/rotations, and Holm-Bonferroni correction within each test family ($\alpha = 0.05$).

- **Test E1 — Harmonic Periodicity of Tick Strokes & Motif Boundaries:**
  - Compute Rayleigh resultant length $R_N = \left|\frac{1}{M}\sum_{j=1}^M e^{i N \theta_j}\right|$ across preregistered target divisions $N \in \{12, 24, 28, 29, 30, 36, 48, 60\}$ on (a) motif-boundary angles (dot-separator centroids & cluster edges) and (b) individual tick-stroke angles.
  - Null: **10,000 circular-uniform draws restricted to the exact same visible angular mask** as `f67r2` (preventing edge-clipping geometry from creating spurious low-order harmonics!).
  - **Controls (must pass before interpreting Voynich):**
    - *Positive controls:* Synthetic `N=12` and `N=30` rings (jitter $\sigma = 1.5^\circ$, identical visible mask) must pass $p_{\text{Holm}} < 0.001$ on their planted $N$.
    - *Negative control:* Synthetic random-cluster decorative border (same segment count and width distribution, random non-overlapping placement inside visible mask) must yield $p_{\text{Holm}} > 0.05$ across all tested $N$.
- **Test E2 — Alignment of Outer Border Boundaries with the 12 Inner Radial Spokes:**
  - Statistic: mean minimum circular distance from each of the 12 inner radial spoke angles $\alpha_k$ to the nearest outer border separator / motif transition (and vice versa).
  - Null: **10,000 rigid circular rotations** $\delta \sim \text{Uniform}[0^\circ, 360^\circ)$ of the border feature set relative to the 12 spokes (preserving the exact internal spacing and autocorrelation of the border).
  - Also test **within-sector uniformity**: count visible ticks and motif units inside each unclipped radial sector and report mean, SD, CV, and range.
- **Test E3 — Alignment & Covariation with the 12 Red-Ink Outer Labels:**
  - Test rigid circular rotation alignment (10,000 rotations) between red-label start/end/mid angles and outer border separators.
  - Test Spearman correlation between each red label's angular span (and EVA word/char count in `f67r2:1–12`) and the border tick/motif count directly above it.
- **Test E4 — `f67r1` Concentric Ring Alignment:**
  - Unroll `f67r1` (`r ∈ [220, 1180]`), extract its 12 inner radial spoke angles and outer-ring ink/gap profile (`f67r1:5`), and test whether outer-ring word gaps align with the 12 radial spokes under 10,000 rigid circular rotations.

## 4. Stopping & Falsification Rules
- **Supported (structured tally / division border):** Controls pass AND at least one preregistered alignment or harmonic test clears $p_{\text{Holm}} < 0.01$ with clear physical effect size (e.g., spoke-to-separator alignment beat by $<1\%$ of rotations, or harmonic $R_N$ clearly above masked null).
- **Falsified / Decorative-Irregular:** Controls pass AND all preregistered harmonic ($N \in \{12, 24, 28, 29, 30, 36, 48, 60\}$), spoke-alignment, and red-label alignment tests fail ($p_{\text{Holm}} \ge 0.05$), showing the outer border is a freehand ornamental hatching/dot band uncoupled from the 12 sectors, lunar/degree counts, and red labels.
