> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 116: Ink-only glyph segmentation and typing evaluation

Goal issue: #447 (the glyph atlas: every glyph located, typed and verified), motivated by the project owner's requirement (verbatim from `scripts115/REPORT115_ATLAS.md`):

> [project hypothesis, see Research Questions in the ledger]

The preregistration is [`scripts116/PREREG116_INK_SEGMENTATION.md`](PREREG116_INK_SEGMENTATION.md), merged at commit `3a28372d` (`410dea5e`) before any segmentation output was measured. This round is **geometry only**. It makes **zero decipherment claims** and **assigns no meanings**.

---

## Verdict

Round 116 split sharply in two: **boundary placement improved with non-overlapping 95% confidence intervals over both prior baselines, while template-based glyph typing regressed severely**, pulling overall end-to-end accuracy and missed-symbol precision far below rounds 112 and 115.

1. **Boundary localization improved (`T2` PASS, `T3` PASS; nulls `N1`/`N2` PASS; controls `P1`/`P2` PASS):**
   - Full ensemble (`r116`, `324` segments on 69 non-empty gold windows): boundary **F1 `0.740`** (`95% CI [0.709, 0.772]`), precision **`0.846`**, recall **`0.658`**.
   - Stroke-graph cuts alone (`r116_a`, `524` segments): boundary **F1 `0.763`** (`[0.738, 0.788]`), precision **`0.816`**, recall **`0.717`**.
   - Prior baselines on the exact same 69 gold windows: **`r112` F1 `0.657`** (`[0.621, 0.691]`, P `0.823`, R `0.546`) and **`r115` F1 `0.656`** (`[0.624, 0.688]`, P `0.804`, R `0.554`).
   - `r116`'s boundary F1 CI lies wholly above both `r112` and `r115`, and `r116` exceeds both random-cut (`N1`, `z = 18.0` F1 / `32.4` one-glyph) and even-pitch (`N2`, `z = 12.2` F1 / `15.4` one-glyph) nulls.

2. **One-glyph containment fell short of target (`T1` FAIL):**
   - `r116` one-glyph share is **`0.537`** (`95% CI [0.478, 0.595]`), failing the preregistered target **`>= 0.70`**.
   - It is slightly higher numerically than `r112` (`0.490`, `[0.424, 0.557]`) and `r115` (`0.483`, `[0.419, 0.548]`), though paired-difference CIs cross zero (`r112 - r116` `[-0.126, 0.034]`; `r115 - r116` `[-0.131, 0.029]`).
   - Adding templates (`r116` vs `r116_a`) substantially reduced over-splitting (`one` rose from `0.355` to `0.537`, paired diff `[0.130, 0.229]`), at a small cost in boundary F1 (`0.763` -> `0.740`, paired diff `[-0.044, -0.004]`).

3. **Type accuracy regressed sharply (and missed-symbol precision collapsed):**
   - `r116` template type accuracy on one-glyph segments is **`0.292`** (`95% CI [0.227, 0.363]`, `50 / 171`), or **`0.322`** when gold `c` is folded to `e`.
   - `r116_a` is **`0.230`** (`[0.168, 0.294]`, `type_n = 183`), or **`0.257`** with `c=e`.
   - Prior baselines on the same gold windows: **`r112` `0.698`** (`[0.624, 0.771]`, `type_n = 189`; `0.767` with `c=e`) and **`r115` `0.695`** (`[0.622, 0.767]`, `type_n = 190`; `0.768` with `c=e`).
   - Consequently, the combined "right glyph in the right box" rate (`one × type_acc`) dropped from `0.342` (`r112`) and `0.336` (`r115`) to **`0.157`** (`0.173` with `c=e`) for `r116`.
   - Blind by-eye precision of `r116`'s `"possibly missed symbols"` pool (`860` candidates, `80` sampled) is **`0.127`** (`9/71`, Wilson 95% CI `[0.068, 0.224]`, `9` unsure), down from round 115's strong-spot precision of `0.79` (`11/14`, `[0.52, 0.92]`).

**Summary judgment:** `data116` provides cleaner ink-driven segment boundaries than forced ZL alignment, but its font v3 NCC template labels are **not reliable glyph types** and cannot yet serve as the confirmed, typed atlas for issue #447.

---

## 1. Targets and controls summary

| Gate / Target / Control | Rule | Measured result | Status | Source |
|---|---|---|---|---|
| Gold boundary gate | Cohen's kappa `>= 0.6` | `0.8812` (`exact = 0.6918`) | **PASS** | `results116/gold/agreement.json` |
| Gold type gate | Cohen's kappa `>= 0.6` | `0.7035` (`raw = 0.7294`, `n = 388`) | **PASS** | `results116/gold/agreement.json` |
| Gold size | `>= 400` gold glyphs | `434` glyphs across `69` non-empty windows (`72` drawn) | **PASS** | `results116/gold_eval.json` |
| **T1**: one-glyph share | `r116 one >= 0.70` (point estimate) | `0.537` (`95% CI [0.478, 0.595]`) | **FAIL** | `results116/gold_eval.json` |
| **T2**: boundary F1 vs `r112` | `r116` F1 95% CI wholly above `r112` CI | `[0.709, 0.772]` vs `[0.621, 0.691]` | **PASS** | `results116/gold_eval.json` |
| **T3**: boundary F1 vs `r115` | `r116` F1 95% CI wholly above `r115` CI | `[0.709, 0.772]` vs `[0.624, 0.688]` | **PASS** | `results116/gold_eval.json` |
| **T4**: type accuracy | Reported vs `r115` (if type kappa `>= 0.6`) | `r116` `0.292` (`0.322` `c=e`) vs `r115` `0.695` (`0.768` `c=e`) | Reported (sharp regression) | `results116/gold_eval.json` |
| **N1**: random cuts (30 seeds) | `z >= 3` on F1 and one-glyph | F1 `z = 18.00` (mean `0.519 ± 0.012`), one `z = 32.41` (mean `0.109 ± 0.013`) | **PASS** | `results116/gold_eval.json` |
| **N2**: even pitch (30 seeds) | `z >= 3` on F1 and one-glyph | F1 `z = 12.23` (mean `0.532 ± 0.017`), one `z = 15.43` (mean `0.206 ± 0.021`) | **PASS** | `results116/gold_eval.json` |
| **P1**: synthetic font v3 (200 lines) | `F1 >= 0.85` and `type_acc >= 0.85` | `F1 = 0.991`, `type_acc = 0.957`, `one = 0.944` | **PASS** | `results116/controls.json` |
| **P2**: real word gaps (300 lines) | Gap `>= 0.25 p` boundary recall `>= 0.95` | `recall = 1.000` (`3,060 / 3,060` gaps) | **PASS** | `results116/controls.json` |

---

## 2. Gold set and blind agreement

72 test windows (4.0 pitches wide, seed `116116`, non-dev pages) were drawn and rendered (`scripts116/1160_gold_windows.py`) stratified by hand (`1: 18`, `2: 18`, `3: 18`, `5: 12`, `4: 3`, `None: 3`) and focus glyph class (`12` each of `gallows`, `bench`, `loop`, `stem`, `round`, `rare`), spanning sections (`herbal: 29`, `text_only: 16`, `stars: 9`, `pharmaceutical: 8`, `biological: 7`, `cosmological: 3`).

- **Two blind passes (`scripts116/1163_gold_agree.py`, `results116/gold/agreement.json`):**
  - Pass A marked `428` glyphs; Pass B marked `435` glyphs; `389` glyphs matched within `±1` grid line on both `L` and `R`.
  - Pooled boundary table (`±1` grid line): `both = 684`, `a_only = 65`, `b_only = 68`, `neither = 2,135` -> **boundary kappa = `0.8812`** (exact-line table: `both = 578`, `a_only = 171`, `b_only = 174`, `neither = 2,029` -> exact kappa = `0.6918`). **Boundary gate PASS (`>= 0.6`).**
  - Matched-glyph types (`388` pairs without `?`): raw agreement **`0.7294`**, **type kappa = `0.7035`**. **Type gate PASS (`>= 0.6`).**
- **Adjudication (`scripts116/1164_adjudicate.py`, `results116/gold/gold.json`):**
  - `191` disputed items across `62` sheets: `106` type disagreements resolved, `45` single-pass glyphs kept, `40` dropped, `0` missing.
  - Final gold set: **`434` gold glyphs** across **`69` non-empty windows** (`389` agreed + `45` adjudicated), with `6` glyphs marked `?`/`other` (excluded from type accuracy), `70` marked `c`, and `34` marked `e`.
- **3 windows without gold (`g007`, `g026`, `g035`):** Both blind passes independently recorded zero glyphs (`g007`: damaged/stained parchment, no writing; `g026`: edge/binding / ruled lines only; `g035`: damaged parchment, no writing). Because `1167_score.py` drops windows with no gold glyphs, all test evaluation metrics are computed over the **`69` non-empty windows** (`434` gold glyphs, `749` merged gold boundaries), while `results116/before_after.json` notes the full 72-window draw.

---

## 3. Dev tuning and frozen weights

Weights were learned solely on the 16 dev windows (`109` dev glyphs, `188` gold boundaries; `Hand 1: 8`, `Hand 2: 6`, `Hand 3: 2`) on the 8 dev pages (`f54r`, `f10r`, `f13r`, `f20v`, `f26r`, `f33r`, `f39v`, `f103r`) using coordinate search over 3 sweeps (`scripts116/1166_tune.py`, `results116/tune_log.json`, `results116/frozen.json`):

- **The project owner's Explore taps (`results116/taps.json`):** Checked read-only on `2026-11-22` prior to tuning: `one_glyph_answers = 0`, `which_symbol_answers = 0`, `used = 0`. Only the single-pass dev sheets (`results116/gold/raw/dev_*.json`) entered tuning.
- **Frozen weights (`results116/frozen.json`):**
  - Cut features: `gap = -6.0`, `ink = 2.66`, `cross = 0.0`, `comp = -2.0`, `vert = 0.6`, `end = -0.4`, `ctc = 0.0`, `asc = 1.0`, `bias = -1.0`.
  - Segment / DP terms: `tm = 5.3067`, `wp = 0.798`, `seg = 0.6`, `beta = 12.0`, `rare = 0.06`.
  - Code SHA-256 prefixes frozen before gold scoring: `lib116.py` (`2e423836397926fd`), `seg116.py` (`58c2a2217f73c643`), `1165_segment.py` (`98c5e25ff1cdaec6`), `score116.py` (`06fc52630c098519`).
- **Dev performance (`results116/frozen.json`):**
  - **Full ensemble (`dev`):** F1 **`0.829`** (`0.8286`), P `0.895`, R `0.771`, one-glyph **`0.770`**, `type_acc = 0.373` (`type_n = 67`, `nseg = 87`).
  - **`a_only` on dev:** F1 `0.822`, P `0.820`, R `0.824`, one-glyph `0.423`, `type_acc = 0.306` (`type_n = 62`, `nseg = 149`).
  - **`noctc` on dev:** Identical to `dev` (`F1 = 0.8286`, `one = 0.7701`, `type_acc = 0.3731`) because `ctc` tuned to **`0.0`** in sweep 0 (`tune_log.json`, raising dev F1 from `0.798` to `0.805` and one-glyph from `0.722` to `0.741`).
  - **Note on `r116_noctc` ablation:** Because the frozen `ctc` weight is `0.0`, `(a)+(c)+(d)` / full-without-`(b)` is mathematically identical to `r116`, so no separate `seg_noctc` run appears in `gold_eval.json` or `before_after.json`.

---

## 4. Main benchmark results (`before_after.json` and `gold_eval.json`)

All metrics below are measured on the **69 non-empty test gold windows (`434` gold glyphs, `749` gold boundaries)** with 2,000 window-cluster bootstrap resamples (`seed = 116116`, `scripts116/1167_score.py`):

| Method | `nseg` | Boundary F1 [95% CI] | P | R | One-glyph [95% CI] | Type acc [95% CI] (`type_n`) | Type acc `c=e` | Right glyph in right box (`c=c` / `c=e`) |
|---|---|---|---|---|---|---|---|---|
| **`r112`** (ZL forced align) | 386 | `0.657` `[0.621, 0.691]` | `0.823` | `0.546` | `0.490` `[0.424, 0.557]` | `0.698` `[0.624, 0.771]` (`189`) | `0.767` | `0.342` / `0.376` |
| **`r115`** (ink+OCR forced align) | 393 | `0.656` `[0.624, 0.688]` | `0.804` | `0.554` | `0.483` `[0.419, 0.548]` | `0.695` `[0.622, 0.767]` (`190`) | `0.768` | `0.336` / `0.372` |
| **`r116_a`** (`(a)` cuts only) | 524 | **`0.763`** `[0.738, 0.788]` | `0.816` | **`0.717`** | `0.355` `[0.312, 0.401]` | `0.230` `[0.168, 0.294]` (`183`) | `0.257` | `0.081` / `0.091` |
| **`r116`** (full / `noctc`) | 324 | **`0.740`** `[0.709, 0.772]` | **`0.846`** | `0.658` | **`0.537`** `[0.478, 0.595]` | `0.292` `[0.227, 0.363]` (`171`) | `0.322` | `0.157` / `0.173` |

*(Source: `results116/before_after.json`, `results116/gold_eval.json`, and `results116/exploratory.json` for `right_glyph_right_box_prereg_types`.)*

### Paired difference 95% CIs (`results116/gold_eval.json`)

| Comparison | Boundary F1 diff 95% CI | One-glyph diff 95% CI |
|---|---|---|
| `r116 - r116_a` | `[-0.044, -0.004]` (`r116_a` higher) | `[0.130, 0.229]` (`r116` higher) |
| `r112 - r116` | `[-0.125, -0.041]` (`r116` higher) | `[-0.126, 0.034]` (crosses 0) |
| `r115 - r116` | `[-0.126, -0.043]` (`r116` higher) | `[-0.131, 0.029]` (crosses 0) |
| `r112 - r116_a` | `[-0.147, -0.066]` (`r116_a` higher) | `[0.056, 0.212]` (`r112` higher) |
| `r115 - r116_a` | `[-0.145, -0.069]` (`r116_a` higher) | `[0.053, 0.207]` (`r115` higher) |
| `r112 - r115` | `[-0.015, 0.013]` (no difference) | `[-0.009, 0.022]` (no difference) |

### Stratified breakdown (`results116/gold_eval.json`)

Across hands, glyph classes, and sections, `r116` beats `r112` and `r115` in boundary F1 on every hand (`1` through `5` and `None`), every focus class (`bench`, `gallows`, `loop`, `rare`, `round`, `stem`), and 5 of 6 sections (`stars` is `0.658` vs `0.675`), while trailing badly in `type_acc` across every stratum:

| Stratum | `r116` F1 / one / type_acc | `r115` F1 / one / type_acc | `r112` F1 / one / type_acc |
|---|---|---|---|
| `hand=1` | `0.756` / `0.528` / `0.342` | `0.667` / `0.563` / `0.776` | `0.683` / `0.593` / `0.765` |
| `hand=2` | `0.749` / `0.557` / `0.326` | `0.686` / `0.545` / `0.722` | `0.691` / `0.562` / `0.704` |
| `hand=3` | `0.711` / `0.500` / `0.341` | `0.635` / `0.396` / `0.800` | `0.642` / `0.362` / `0.789` |
| `hand=4` | `0.845` / `0.450` / `0.111` | `0.600` / `0.471` / `0.625` | `0.600` / `0.471` / `0.500` |
| `hand=5` | `0.737` / `0.636` / `0.176` | `0.681` / `0.456` / `0.419` | `0.648` / `0.492` / `0.500` |
| `hand=None` | `0.667` / `0.429` / `0.333` | `0.531` / `0.381` / `0.625` | `0.531` / `0.381` / `0.750` |
| `cls=bench` | `0.720` / `0.529` / `0.320` | `0.626` / `0.516` / `0.750` | `0.619` / `0.532` / `0.727` |
| `cls=gallows` | `0.738` / `0.564` / `0.323` | `0.697` / `0.533` / `0.650` | `0.715` / `0.547` / `0.683` |
| `cls=loop` | `0.774` / `0.596` / `0.424` | `0.615` / `0.540` / `0.735` | `0.632` / `0.547` / `0.771` |
| `cls=rare` | `0.698` / `0.413` / `0.211` | `0.652` / `0.293` / `0.824` | `0.652` / `0.304` / `0.765` |
| `cls=round` | `0.743` / `0.541` / `0.152` | `0.679` / `0.522` / `0.556` | `0.645` / `0.492` / `0.531` |
| `cls=stem` | `0.757` / `0.556` / `0.300` | `0.667` / `0.470` / `0.742` | `0.673` / `0.484` / `0.742` |

---

## 5. Nulls and positive controls

- **Null `N1` (random cuts, 30 seeds; `results116/gold_eval.json`):**
  - Boundary F1: mean `0.5195`, sd `0.0123`, `r116` **`z = 18.00`**, ratio `1.425`.
  - One-glyph share: mean `0.1087`, sd `0.0132`, `r116` **`z = 32.41`**, ratio `4.941`.
- **Null `N2` (even pitch, 30 seeds; `results116/gold_eval.json`):**
  - Boundary F1: mean `0.5325`, sd `0.0170`, `r116` **`z = 12.23`**, ratio `1.390`.
  - One-glyph share: mean `0.2058`, sd `0.0215`, `r116` **`z = 15.43`**, ratio `2.610`.
- **Positive control `P1` (200 synthetic font v3 lines, `(a)+(c)+(d)`; `results116/controls.json`):**
  - `nseg = 4,093`, `nglyph = 3,960`, `ngold_b = 7,045`, `type_n = 3,863`.
  - Boundary **F1 `0.991`** (P `0.994`, R `0.988`), one-glyph **`0.944`**, type accuracy **`0.957`**. **PASS** (`>= 0.85` on both).
- **Positive control `P2` (300 random non-dev real lines; `results116/controls.json`):**
  - `3,060` own-ink gaps `>= 0.25 p`; `3,060` contained a segment boundary (**recall = `1.000`**). **PASS** (`>= 0.95`).

---

## 6. Book reconciliation and missed-symbol evaluation

### Whole-book reconciliation (`results116/reconcile.json`, `data116/`)

Running `1165_segment.py` and `1169_reconcile.py` across all **`3,462` mapped lines** on `171` pages (`103` pages / `1,627` lines using `stroketrace v2`, `68` pages / `1,835` lines falling back to `stroketrace v1` — verified from `data116/ink_glyphs/ink_glyphs.jsonl.gz`) produced:

- **Total ink segments:** `124,024`
- **Aligned to a ZL unit:** `110,379` (`89.0%`)
- **Template type equals aligned ZL unit:** `33,068` (`26.7%` of all segments; `30.0%` of ZL-aligned segments — closely consistent with the `0.292` by-eye template accuracy)
- **Atlas types with instances (`data116/atlas/`, version `116.1`):** `106`
- **Missed-symbol candidates (`data116/missed_symbols.json`):** `860` segments (`conf >= 0.5`, width `<= 1.2 p`, aligned to no ZL, RF1b, or v101 unit).

### Missed-symbol by-eye precision (`results116/missed_eval.json`, `missed_key.json`)

80 candidates stratified by confidence tercile were judged blind on 10 sheets (`1170_missed_sheets.py`, `results116/gold/raw/MISSED1.json`):

| Subset | `y` (real missed) | `n` (not missed) | `u` (unsure) | Precision `y/(y+n)` | Wilson 95% CI |
|---|---|---|---|---|---|
| **All (`n = 80`)** | **9** | **62** | **9** | **`0.127`** | **`[0.068, 0.224]`** |
| Tercile low | 2 | 21 | 4 | `0.087` | `[0.024, 0.268]` |
| Tercile mid | 5 | 20 | 2 | `0.200` | `[0.089, 0.391]` |
| Tercile high | 2 | 21 | 3 | `0.087` | `[0.024, 0.268]` |
| Not seen in OCR training | 3 | 12 | 5 | `0.200` | `[0.070, 0.452]` |

- **Projected real missed spots in the 860 pool:** `109` (`860 × 0.127`).
- **Why precision collapsed (vs `0.79 [0.52, 0.92]` in round 115):** Of the `860` candidates in `data116/missed_symbols.json`, **`802` (`93.3%`)** were typed by the template matcher as standalone `'` (plume), `49` as `sh`, `4` as `y`, and `1` each of `@159`, `p`, `i`, `q`, `m`. Because ZL/RF1b/v101 have no standalone `'` unit (only `sh`), any small ink fragment or tail matched to the `'` SVG template automatically became unaligned. In the 80-item blind sample (`missed_key.json`), `72` items were `'` (`4 y / 59 n / 9 u`, precision `4/63 = 0.063`), `2` were `y` (`0 y / 2 n`), and `6` were `sh` (`5 y / 1 n`, precision `0.833`).

---

## 7. Exploratory post-hoc analysis (`results116/exploratory.json`)

*Explicitly exploratory, run after preregistered scoring (`scripts116/1171_exploratory.py`), not a preregistered claim.*

Keeping `r116`'s ink-derived segments (`one = 0.537`) and substituting the post-hoc aligned ZL unit (`1169_reconcile.py`) in place of the font v3 template type yields:

| Typing rule on `r116` segments | `one` | `type_acc` (`type_n`) | Right glyph in right box |
|---|---|---|---|
| `template` (preregistered `r116`) | `0.537` | `0.292` (`171`) | `0.157` |
| `template` (`c=e`) | `0.537` | `0.322` (`171`) | `0.173` |
| `zl_aligned` (where aligned) | `0.537` | `0.567` (`164`) | `0.305` |
| `zl_aligned` (`c=e`) | `0.537` | `0.622` (`164`) | `0.334` |
| `zl_aligned_else_template` | `0.537` | `0.550` (`171`) | `0.295` |
| `zl_aligned_else_template` (`c=e`) | `0.537` | `0.602` (`171`) | `0.323` |

Even with ZL-reconciled typing, `r116`'s right-glyph-in-right-box (`0.305` / `0.334`) does not exceed `r112` (`0.342` / `0.376`) or `r115` (`0.336` / `0.372`).

---

## 8. Deviations from preregistration

All deviations below occurred in code committed/preserved prior to scoring and are listed per preregistration section 9:

1. **D1 — Gold sheet vertical band and target-line markers (`scripts116/1160_gold_windows.py`, before gold labelling):** Sheet crops used `SHEET_BAND = (-0.95, 0.55)` pitches relative to `cy` rather than `(-1.6, 0.9)`, and added green arrows marking the target line at the left and right edges to prevent cross-line confusion. Similarly, `lib116.py` set the segmentation strip band to `STRIP = (-1.0, 0.6)` pitches around `cy` instead of `(-1.6, 0.9)`.
2. **D2 — Additional `c=e` type-accuracy column (`scripts116/1167_score.py`, at scoring time):** Alongside the preregistered exact folded `type_acc`, `1167_score.py` reports `type_acc_c_as_e` because blind by-eye labellers marked `70` gold glyphs as `c` vs `34` as `e` from isolated shapes on the reference panel.
3. **CTC ablation collapsed (`scripts116/1166_tune.py`, `1167_score.py`, after tuning):** Because coordinate search tuned `ctc` weight to `0.0` on dev pages, `r116_noctc` (`(a)+(c)+(d)`) is identical to `r116`, and only `r116` and `r116_a` were scored separately on the gold set.
4. **P2 sampling and column band (`scripts116/1168_controls.py`, before control scoring):** P2 was evaluated on a seeded 300-line sample of non-dev lines rather than all non-dev lines, and checked empty columns of `colink` (full strip) rather than the core band alone.

---

## 9. Honest limits and implications for issue #447

1. **Why synthetic `P1` passed at `0.957` type accuracy while real manuscript ink dropped to `0.292`:**
   - `seg116.py` types each segment solely by normalized cross-correlation (NCC) of a coarse `24 × 16` Gaussian-blurred crop (`XH_D = 12 px`, `DS = 3`) against font v3 SVG master templates at three uniform scales (`0.85, 1.0, 1.15`).
   - On synthetic lines rendered from those exact SVGs (`P1`), template matching is nearly trivial (`type_acc = 0.957`). On real 15th-century ink, stroke width, slant, baseline jitter, and ligatures exceed uniform template NCC: on the `171` one-glyph segments in `gold_eval`, `r116` frequently confused `o` with `e` (`9`) and `a` (`8`), `c` with `e` (`5`) and `i` (`5`), `d` with `l` (`3`), and `o` with `f` (`3`), while matching small fragments across the book to standalone `'`.
   - By contrast, round 115 used OCR v2 plus a k-NN classifier over real flagged-clean manuscript crops (`0.776` leave-page-out accuracy), achieving `0.695` by-eye type accuracy on the same gold glyphs.
2. **Dev-to-test generalization gap:** Dev tuning on 16 windows (`0` the project owner taps available) reached `F1 = 0.829` and `one = 0.770`, whereas held-out 69 test windows dropped to `F1 = 0.740` and `one = 0.537` (`T1` fail).
3. **Partial coverage of `stroketrace v2`:** `103` of `171` pages (`1,627` of `3,462` lines) used `stroketrace v2`; the remaining `68` pages (`1,835` lines) fell back to `v1`.
4. **Next step for #447:** Round 116 confirms that **pure ink-geometry cuts (`F1 = 0.740`–`0.763`) locate glyph boundaries substantially better than ZL forced alignment (`0.656`–`0.657`)**, but reliable atlas typing cannot come from SVG template NCC. Fixing #447 requires separating the two tasks cleanly: keep ink-based boundary segmentation (and improve splitting of touching strokes to raise `one` from `0.537` toward `>= 0.70`), and pair those segments with a classifier trained on **real manuscript ink crops** rather than synthetic font SVGs.
