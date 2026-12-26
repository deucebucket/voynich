> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 130: `@165` Under Sharper Registered Shape Metrics (`AUC >= 0.90`) + `cho + {l, r, m, y}` Context Test

- **Issue**: `source issue #376` (Review 3, Proposal 7 — final open Review 3 proposal; resolves Round 110 T3's `inconclusive` verdict)
- **Date**: 2026-11-24
- **Scope**: Purely geometric, visual, and distributional measurement. **No decipherment claims and no assigned meanings.**
- **Ownership boundary**: Read-only on `scripts95/` and `results95/`; all Round 130 intermediates live exclusively in `var/r130/` (gitignored) and outputs in `scripts130/` + `results130/`.
- **Blind rule**: All shape-metric controls (`G1_AUC`, `G2_ACC`, `G3_PLANTED_M`, `G4_SINGLETON_SPEC`) and context-test leave-one-out controls (`PC-CTX`) are executed and audited (`scripts130/1301_controls_pilot.py` → `results130/controls_pilot130.json`) BEFORE scoring any `@165` trace (`scripts130/1302_run_voynich.py` → `results130/at165_sharp130.json`).

---

## 1. Why Round 110 T3 Was Inconclusive

Round 110 T3 (`PR #464`) scored `@165` against the 22 Font v3 glyph classes using the Round-45 merchant-mark metric (rotation-invariant Hu moments + 6 scalar topology features + 8-orientation Chamfer). Because that metric discards fixed upright orientation and local stroke geometry:
- Held-out `m` member vs non-member AUC was only **`0.77`** (held-out 22-class nearest accuracy only **`0.377`** clean / **`0.231`** fast-hand).
- **100% (22/22)** of the other single-example codes (`@131 ... @244`) fell "inside" a candidate class (`91%` inside `m` alone!), making `@165`'s `TI = 0.73` non-specific.
- The `cho + {l, r, m, y}` positional and neighborhood context test specified in `#376` was not run.

Issue `#376`'s closing requirements explicitly specify:
1. A **sharper registered shape metric achieving `AUC >= 0.90` on held-out crops** (e.g. fixed-orientation registered skeleton/stroke overlap against class crops & masters), tested across **every `@165` trace**, planted-descender `m` controls, all 22 `@`-singletons, AND the best `composite_165` composite (`Hudd 93 + rotated d` and overall best `Hudd + d`).
2. The **`cho + {l, r, m, y}` (and extended `{d, g, n, s}`) positional and neighborhood context test** for `cho@165` on `f54r:11`.

---

## 2. Pillar A — Sharper Registered Fixed-Orientation Shape Metrics

### Dataset
- Extract clean real glyph crops for the exact 22 ordinary Voynich glyph classes of Round 110 (`a, d, e, f, g, i, k, l, lig_ch, lig_ckh, lig_cph, lig_cth, lig_sh, m, n, o, p, q, r, s, t, y`) directly from `MAIN_REPO` page scans via `scripts95/common95.py::crop_any` + `951_masters.score_crop` clean filter (cached read-only in `var/r130/crops/`).
- Split per class (seed `130500`): up to `50` train members and up to `25` held-out crops (`min_members = 8`).
- Primary final-glyph candidates (per `#376`): `CAND_PRIMARY = ("m", "l", "r", "y", "g")`; extended `CAND_EXT = ("m", "l", "r", "y", "g", "d", "n", "s")`.
- Queries (scored ONLY after controls pass):
  1. `at165_corrected_head_stem` (primary — PR #358 trace)
  2. `at165_corrected_head_stem_foot`
  3. `at165_without_diagonal`
  4. `at165_with_diagonal`
  5. `at165_v2_svg`
  - Plus direct comparison targets on the exact same metrics:
    - `comp_hudd93_d`: the project owner's composite (`Hudd 93 + rotated v2 d` at `composite_165`'s optimal parameters)
    - `comp_hudd161_d`: overall best composite from `composite_165` (`hudd.161 + rotated v2 d`)
    - `f54r_l11_dam_m`: the actual `m` crop of `dam` on the same line (`f54r:11`) if present in aligned records (plus Font v3 unified masters `VoynichWorkshop/*.svg`).

### Metrics (Fixed Upright Orientation — No Rotations or Mirror Flips)
Every mask is tightly cropped to its ink box and fit aspect-ratio-preservingly inside `48×48` centered in a `64×64` canvas. From the binary mask we compute (a) its 1-px Zhang-Suen skeleton `sk` + Euclidean distance transform `DT(sk)` and (b) a 4-channel unsigned stroke-orientation field `(0°, 45°, 90°, 135°)` smoothed with Gaussian `sigma = 2.0 px`.

1. **`D_reg` (Full-Glyph Registered Skeleton + Orientation Distance)**:
   - Align `A` to `B` over shifts `(dx, dy) in [-6..+6]^2` (coarse step 2, fine step 1) maximizing oriented-field cosine similarity.
   - At optimal shift:
     - `d_chamfer_sym = 0.5 * (mean(DT_B[sk_A]) + mean(DT_A[sk_B])) / 12.0`
     - `d_ori = 1.0 - cos_sim(ori_A, ori_B)`
     - `d_iou = 1.0 - soft_skel_IoU(sk_A, sk_B, dilate_r=2)`
     - `D_reg = 0.45 * d_chamfer_sym + 0.35 * d_ori + 0.20 * d_iou`.
   - Tests whether `@165` **as a complete glyph** matches any ordinary glyph class (or a composite).

2. **`D_head` (Scale-Registered Descender-Tolerant Head/Body Distance)**:
   - Specifically tests the `#376` **"ordinary final glyph + added descender"** hypothesis without bbox-height shrinkage bias.
   - Search scale `s in {0.55, 0.70, 0.85, 1.00, 1.15}` scaling template `T` relative to query `Q`, and shifts `(dx, dy)` placing `T` onto `Q`'s upper/main body.
   - At optimal `(s*, dx*, dy*)`, define `head_mask(Q)` as all pixels of `Q` with `y <= y_bottom(T_placed) + 4 px` (allowing any extra downward descender below `T`'s baseline without penalty, while still penalizing unexplained ink in the upper body!):
     - `d_T_to_Q = mean(DT_Q[sk_T]) / (12.0 * s*)`
     - `d_Qhead_to_T = mean(DT_T[sk_Q & head_mask]) / (12.0 * s*)` (if `sk_Q & head_mask` non-empty)
     - `d_ori_head = 1.0 - cos_sim(ori_T, ori_Q)` restricted to `dilate(T, 5) | head_mask`
     - `D_head = 0.35 * d_T_to_Q + 0.25 * d_Qhead_to_T + 0.40 * d_ori_head`.

3. **Class Score & Twin Index (`TI`)**:
   - For class `X`, score `s_q(X)` = median distance to the `k = 10` nearest train members of `X` (for classes with `<= 10` members, median over all members; also report distance to class medoid / Font v3 master).
   - Member LOO score `s_LOO(i, X)` = median distance to the `k = 10` nearest other train members of `X`.
   - **`TI(Q, X) = s_q(X) / median(s_LOO(X))`**; **`inside(Q, X)` iff `s_q(X) <= p95(s_LOO(X))`**.

### Calibration Gates (MUST pass on blind controls BEFORE scoring `@165`)
| Gate | Metric | Requirement |
|---|---|---|
| **`G1_AUC`** | `D_reg` & `D_head` | Held-out member vs non-member ROC AUC **`>= 0.90`** for `m` AND mean AUC **`>= 0.90`** across all 22 classes (and `>= 0.90` on `{m, l, r, y, g}`). |
| **`G2_ACC`** | `D_reg` | Held-out 22-class nearest-class (`min TI`) accuracy **`>= 0.70`** (vs chance `0.045` and Round 110's `0.377`). |
| **`G3_PLANTED_M`** | `D_head` | On `PC-PLANTED-DESCENDER` (all held-out `m` crops with a synthetic `1.0 * xh` vertical descender on the right leg): **`>= 80%` inside `m`** AND **`>= 60%` nearest `m`**. |
| **`G4_SINGLETON_SPEC`** | `D_reg` & `D_head` | On `NC-SINGLETONS` (all 22 other `@`-singletons `at131 ... at244`): share inside `m` **`<= 0.25`** AND share inside any of `{m, l, r, y, g}` **`<= 0.50`** (fixing Round 110's `91%` / `100%` false-inside bug!). |

---

## 3. Pillar B — `cho + {l, r, m, y}` Positional & Neighborhood Context Test

Evaluate `cho@165` (`f54r:11`, Hand 1, Herbal A, `line_in_paragraph = 6`, word index `6 / 12`, normalized line position `pos = 6/11 = 0.545`, `is_eol = 0`, `is_bol = 0`, `prev = chor`, `next = dam`) against every `cho + X` class (`chol, chor, chos, chom, chod, choy, chog`) AND against all words ending in `-X` (`-m, -l, -r, -y, -g, -d, -n, -s`) in Herbal A / Hand 1:
1. **Stratum presence**: count & relative frequency in Herbal A and Hand 1.
2. **Line-finality & normalized line position**: exact `P(is_eol = 1)` vs `P(is_eol = 0)` and exact empirical distribution of `pos = wi / (n_words - 1)` (reporting percentile and two-sided empirical p-value of `pos = 0.545`, plus Fisher exact / binomial test on non-line-finality for `-m` / `chom`!).
3. **Paragraph-line position**: `P(line_in_paragraph > 1)` (interior line vs paragraph-first line).
4. **Immediate neighborhood**: empirical frequency of `prev == "chor"` / `prev_stem == "cho"`, `next == "dam"` / `next_initial == "d"` / `next_final == "m"`, and a combined leave-one-out naive-Bayes log-likelihood score (`stratum + is_eol + pos_bin + prev_class + next_class`), validated on held-out occurrences (`PC-CTX`).

---

## 4. Preregistered Decision Rule

| Verdict | Criteria |
|---|---|
| **`VARIANT_OF_ORDINARY_GLYPH (X)`** | Primary trace (`corrected_head_stem`) has `TI(X) <= 1.25` and `inside(X) == True` on a gate-passing metric (`D_reg` or `D_head`), `TI(X) < TI(composite)` for both composites, AND `cho + X` is contextually compatible with `f54r:11` (non-EOL Herbal A/Hand 1 mid-line). |
| **`EMBELLISHED_HEAD_WITH_DESCENDER_OR_CONFLICT`** | Primary trace's **head** matches an ordinary glyph `X` on `D_head` (`inside(X) == True`, `nearest == X`) while full-glyph `D_reg` rejects it (`TI > 1.5` / outside) OR shape and context disagree (e.g., shape matches `m` head while `chom`/`-m` is overwhelmingly line-final and rare mid-line). |
| **`DISTINCT_SIGN`** | Primary trace is outside ALL ordinary candidate classes (`TI > 1.5` / `inside == False`) on BOTH `D_reg` and `D_head` (after all 4 gates pass, including `G3_PLANTED_M`). |
| **`COMPOSITE_BETTER_THAN_ORDINARY`** | `D_reg(@165, comp_hudd93_d)` or `D_reg(@165, comp_hudd161_d)` is strictly lower than `s_q(X)` for every ordinary glyph `X` AND inside the ordinary-glyph intra-class scale (`TI_comp <= 1.25`). |
