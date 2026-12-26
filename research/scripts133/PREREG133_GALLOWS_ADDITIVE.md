> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 133: Gallows as Additive Strokes — Registered Difference Images Per Hand (`#296`)

- **Issue**: `source issue #296` (Review 1, Proposal 9; replaces the failed `d`-template instrument of Rounds 61/61b/61c)
- **Date**: 2026-11-24
- **Scope**: Purely geometric and morphological stroke measurement. **No decipherment claims and no assigned meanings.**
- **Ownership boundary**: Read-only on `results95/font_v3/glyphs/` and `var/r130/crops_r130.pkl`; outputs exclusively in `scripts133/` and `results133/`.
- **Blind rule**: All positive (`PC-CISTERCIAN`: medieval Cistercian additive numeral pairs with handwriting jitter; `PC-VOY-ADD`: synthetic common stroke added to real Voynich glyph crops) and negative (`NC-RAND-PAIRS`: random Voynich ordinary-letter pairs of matched ink-length ordering) controls (`scripts133/1331_controls_pilot.py`) are executed and audited BEFORE computing real Voynich gallows `k/t/f/p` difference images (`scripts133/1332_run_voynich.py`).

---

## 1. Motivation & Audit (from `#296`)

Rounds 61, 61b, and 61c tested whether gallows contain an embedded `d` using a template detector that failed its positive control. Review 1 (`#296`) proposes a direct, model-free geometric test:
1. **Ink / skeleton length ordering per hand**: If `t` is built from `k` plus an added stroke, and `p` from `f` plus the **same** added stroke, then registered median skeleton length (and ink area) must order **`k < t`** and **`f < p`** in every hand.
2. **Containment (`subsumption`)**: When `k` is registered onto `t` (and `f` onto `p`) at fixed upright orientation and common x-height scale, the base glyph (`k`, `f`) should be largely contained inside the extended glyph (`t`, `p`).
3. **Registered difference-image match (`diff(p - f)` vs `diff(t - k)`)**: After optimal translation registration of `f` onto `p` and `k` onto `t`, the residual added-stroke masks `D_pf = skel(p) \ dilate(f)` and `D_tk = skel(t) \ dilate(k)` should register onto each other with high dilated-skeleton IoU (**`>= 0.50`** expected for a true added stroke vs **`<= 0.20`** for random pairs!).

**Data coverage & purity audit**:
- Round-22 aligned crops cover `90` pages with `~0.79` automatic label purity (per `#296`). We therefore evaluate **BOTH**:
  - **Track A (Real clean crops, per hand)**: Clean Round-22/95 crops from `var/r130/crops_r130.pkl` (`Hands 1 & 2` have `>= 8` clean crops for all four gallows `k, t, f, p`: Hand 1 `k=20, t=20, f=8, p=33`; Hand 2 `k=19, t=17, f=19, p=31`; Hands 3 & 5 reported descriptively where `n_f < 5`), building registered pixel-median prototypes per hand.
  - **Track B (Curated Font v3 per-hand & unified masters, read-only)**: `results95/font_v3/glyphs/VoynichWorkshop-Hand{1..5}/{k,t,f,p}.svg` and `VoynichWorkshop/{k,t,f,p}.svg` (which already underwent visual QA / completeness checks in Round 95, controlling for Round-22 `f/p` label noise!).

---

## 2. Registration & Difference-Image Metrics

All shapes are rendered at a **common scale** (for Track A: native `common95` x-height `XH = 48 px` canvas; for Track B: identical SVG em-box scale `1000 px → 128×128` canvas) at fixed upright orientation:
1. **Optimal sub-glyph registration (`A -> B`)**: Search integer translations `(dx, dy)` maximizing soft skeleton recall of `A` inside `B` (`mean(exp(-DT_B[sk_A]^2 / (2*sigma^2)))`, `sigma = 3 px`) with a small overlap tie-breaker.
2. **Containment (`contain(A in B)`)**: Fraction of `sk(A)` within `r = 4 px` of `sk(B)` at optimal shift.
3. **Residual added-stroke mask (`D(B - A)`)**: Pixels of `sk(B)` at distance `> r_sub = 4 px` from shifted `sk(A)` (representing the extra stroke(s) in `B` absent from `A`).
4. **Difference-image registration (`IoU_diff`)**: Dilate `D(p - f)` and `D(t - k)` by radius `r_dil = 3 px`, align `D(p - f)` onto `D(t - k)` over translations `(dx, dy)` maximizing dilated IoU, and record **`IoU_diff`**, **soft skeleton F1**, and **stroke-orientation cosine**!

---

## 3. Blind Controls & Gates (Piloted Before Voynich Gallows)

| Control | Setup | Gate |
|---|---|---|
| **`PC-CISTERCIAN`** | `20` Cistercian additive numeral pairs `(A1, B1)` vs `(A2, B2)` where `B1 = A1 + S` and `B2 = A2 + S` (same added bar/diagonal/loop stroke `S`, rendered with handwriting jitter across `15` synthetic crops per glyph) | `L(A) < L(B)` 100%, `contain >= 0.80`, **`mean IoU_diff >= 0.55`** |
| **`PC-VOY-ADD`** | `20` pairs of real non-gallows Voynich glyphs `(A1, A2)` from `crops_r130.pkl` with the **same** synthetic stroke `S` (bar/arch/leg) added to both (`B1 = A1 + S`, `B2 = A2 + S`) | **`mean IoU_diff >= 0.55`** |
| **`NC-RAND-PAIRS`** | `100` random quads `(A1, B1, A2, B2)` of distinct non-gallows Voynich glyphs with matched length ordering `L(A1) < L(B1)` and `L(A2) < L(B2)` | **`mean IoU_diff <= 0.25`** (expected `<= 0.20`), `95th percentile < 0.50` |

---

## 4. Preregistered Decision Rule

| Verdict | Criteria |
|---|---|
| **`ADDITIVE_STROKE_SUPPORTED`** | `L(k) < L(t)` AND `L(f) < L(p)` across audited hands, `contain >= 0.65`, AND registered **`IoU_diff(p - f, t - k) >= 0.50`** (`p < 0.01` vs `NC-RAND-PAIRS`). |
| **`PARTIAL_SHARED_BASE_DIFFERENT_ADDITION`** | Length ordering & containment hold (`k < t, f < p`), OR `p - f` and `t - k` show partial overlap (`0.25 < IoU_diff < 0.50`), indicating related morphology without a single identical additive stroke. |
| **`NOT_SINGLE_ADDITIVE_STROKE (FALSIFIED)`** | Length ordering fails (`k >= t` or `f >= p`) OR `IoU_diff(p - f, t - k)` falls inside the `NC-RAND-PAIRS` distribution (`p >= 0.05` or `IoU_diff <= 0.25`). |
