> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 111 Addendum A report: `s` as `c`/`e` + hook (`P_plume`) and Round 102 carving test

**Preregistration:** [`scripts111/ADDENDUM111A_S_HOOK_CARVING.md`](ADDENDUM111A_S_HOOK_CARVING.md) (parent [`scripts111/PREREG111_BENCH_MARKS.md`](PREREG111_BENCH_MARKS.md), complementary corpus-level preregistration [`scripts117/PREREG117_STROKE_PRIMITIVES.md`](../scripts117/PREREG117_STROKE_PRIMITIVES.md)).  
**Scripts:** [`scripts111/1119_s_hook_plumes.py`](1119_s_hook_plumes.py) (Part 1: Plume Checks 1–3 & controls) and [`scripts111/1119b_s_hook_carving.py`](1119b_s_hook_carving.py) (Part 2: Round 102 I1 & I2 carving test & controls).  
**Outputs:** `results111/addendum111a_plumes.json`, `results111/addendum111a_carving.json`, and `results111/addendum111a/f2r_s_sh_contact_sheet.png`.  
**Rules:** Structural, distributional, and physical stroke measurements only — no decipherment claims and no meanings assigned to any glyph, hook, or modifier.

---

## 1. Verdict

**Overall Verdict: Graphical upper-hook morphology on `s` is real and not an `f2r` interlinear-intrusion artifact (Plume Check 3 PASS; Plume Check 1 relative-distance test shows `s`'s upper hook is closer to `sh`'s plume than `sh` is to `r_arch` or `y_hook`, `p = 0.003` / `0.001`), but `s` and `sh` hooks remain geometrically distinct (`z = +5.86`, `p = 0.001`), `s`↔`e` is positionally complementary rather than an interchangeable twin pair (`10.28%` twin rate vs `40.38%` for `sh`↔`ch`, `p_holm = 0.6239`), and compositional carving `s = e + P_plume` is NOT SUPPORTED under Round 102 I1/I2 (`S_SUF` `z = +0.44`, `p_holm = 1.0`; `BOTH_SHARED_SUF` `z = -0.52`, `p_holm = 0.9756`; I1 negative-control gate also flags raw `Delta <= 0` as anti-conservative on Voynich 1-to-2 splits).**

1. **Part 1 — Three Plume Checks (`results111/addendum111a_plumes.json`, discovery folio `f2r` quarantined from primary metrics):**
   - **Controls (all passed before reading Voynich verdicts):** Synthetic `plume` vs `bar` (`L2 = 5.0651`, `z = +21.72`, `p = 0.002`, PASS), real Voynich `sh` upper plume vs `ch` flat top (`L2 = 2.5672`, `z = +26.41`, `p = 0.002`, PASS), and 30 seeded 50/50 within-page splits of `sh` plumes (`false_rejection_rate = 0.0667 <= 0.10`, PASS).
   - **Plume Check 1 (`s` hook vs `sh` plume geometry, stroke-length normalized to eliminate box-width & `xh`-slicing circularity):**
     - On `data112`-clean instances (`f2r` quarantined; Hands 1 and 2; `n_s = 190`, `n_sh = 402`), the inflection-extracted upper hook of `s` and the plume of `sh` are **not identical** (`L2 = 1.7380` vs permutation null `1.2937 ± 0.0758`, `z = +5.863`, `p = 0.001`; above-`T` extractor `L2 = 1.5046`, `z = +6.756`, `p = 0.001`). Specifically, `s` hooks have higher total turning/curl (`turn_rad` `z = +9.94`, `curl_total` `z = +6.49`, `p_holm < 0.0001`), lower straightness (`z = -5.98`), and narrower horizontal span per unit stroke length (`span_w_L` `z = -6.14`).
     - However, in the **relative-distance test** (`n_s = 190`, `n_sh = 402`, `n_r = 785`, `n_y = 1704`), `s`'s upper hook is **significantly closer to the `sh` plume (`d(s, sh) = 1.6067`, 95% CI `[1.4107, 1.8543]`) than the `sh` plume is to the `r` top arch (`d(sh, r) = 1.9065`, `[1.7671, 2.0617]`, `Delta = -0.2998`, `p = 0.003`) or the `y` hook (`d(sh, y) = 2.6457`, `[2.5391, 2.7797]`, `Delta = -1.0389`, `p = 0.001`)**, while `s`'s hook is closest of all to the `r` top arch (`d(s, r) = 0.7748`), consistent with `s` and `r` sharing a `2`-shaped upper arch (`c + arch`).
   - **Plume Check 2 (`s`↔`e` and `s`↔`c` twin rate vs `sh`↔`ch` anchor, `f2r` quarantined, marked exploratory on `10b` and replicated on `GC2a-n` v101):**
     - On `f2r`-quarantined Corpus `10b` (`34,969` tokens), the `sh`↔`ch` anchor has a **`40.38%`** word-type twin rate (`472 / 1,169` `sh` types have an attested `ch` twin vs `6.88% ± 8.26%` across 156 frequency-matched null pairs, `p_emp = 0.0191`) with near-identical word-initial rates (`71.77%` vs `70.25%`, excess `+0.0152`).
     - By contrast, **`s`↔`e`** has only a **`10.28%`** word-type twin rate (`85 / 827` `s` types vs null mean `9.82% ± 12.34%` across 342 frequency-matched pairs, `p_emp = 0.3120`, `p_holm = 0.6239`), while `s` exhibits a massive **`+50.99%` word-initial excess** over `e` (`P(initial | s) = 51.57%` vs `P(initial | e) = 0.57%`) and shorter post-glyph remainder (`-0.6362` units).
     - Independent **v101 (`GC2a-n`) replication** confirms the exact same split: the v101 bench pair `2`↔`1` (`sh`↔`ch`) has a **`50.60%`** twin rate (`550 / 1,087`, `p_holm = 0.0175`), whereas `s`↔`c` has only a **`7.82%`** twin rate (`82 / 1,049` vs null `8.25%`, `p_holm = 0.6404`, word-initial excess `+48.12%`).
   - **Plume Check 3 (Word-initial `s` / `2aiin`-type words + `f2r` diagonal intrusion audit):**
     - Across the aligned corpus (`f2r` excluded), `57.69%` (`30 / 52`) of clean word-initial `s` instances (`59.52%` in the `saiin`/`2aiin` family) and `66.36%` (`71 / 107`) of clean medial/final `s` instances trace as **two or more stroke components** (`c`-curve + upper hook), with `80.00%` (initial) and `90.83%` (medial/final) protruding above the local x-height top `T`. Word-initial `s` differs significantly in geometry from medial/final `s` (`L2 = 1.3746` vs null `0.7277 ± 0.1689`, `z = +3.831`, `p = 0.001`), driven by a longer post-apex downstroke (`after_len_L` `z = +3.69`, `p_holm = 0.0034`; `after_drop_L` `z = +3.11`, `p_holm = 0.0223`) and `53.8%` `two`-class curl (`28 / 52`) vs `34.6%` (`37 / 107`) in medial/final `s`.
     - On discovery folio **`f2r`** (`13` `s`, `14` `sh`, `27` `ch`, `16` `e`, `2` `c`, `13` `r`, `48` `y` in `data112`), `8 / 13` `s` instances are flagged by `data112` (`MERGED: 4`, `AMBIGUOUS: 3`, `INTRUSION: 3`, `DRAWING: 2`, with `f2r:1` `ckholsy` carrying a `comp_top < T - 1.5 xh` interlinear diagonal intrusion). However, across the **`5 / 13` strictly `CLEAN` `f2r` `s` instances** with zero interlinear intrusion (`f2r:6` `saiin`, `f2r:6` `sor`, `f2r:9` `dls`, `f2r:11` `olsaiin`, `f2r:12` `saiin`), **`5 / 5` (`100.0%`)** trace as multi-component glyphs with an upper hook above `T` (`3 arc`, `2 two`). Thus the project owner's visual observation on `f2r` is **genuine glyph morphology, not an interlinear diagonal-stroke artifact**.
2. **Part 2 — Round 102 I1 & I2 Carving Test (`results111/addendum111a_carving.json`):**
   - **I1 Negative-Control Gate Failure (Anti-Conservatism of Raw `Delta <= 0` on Voynich 1-to-2 Splits):** While 35/35 random 1-to-2 glyph splits on undistorted `latin_bede` worsen held-out code length (`mean_delta = +0.08835 ± 0.06031 bits/word`, `false_support_rate = 0.0000`, PASS), `34 / 35` (`97.14%`) random 1-to-2 glyph splits (`X -> A + P_rand`) on Voynich `10b` yield `Delta < 0` (`mean_delta = -0.00419 ± 0.00376 bits/word`) because expanding one unit into two tokens inside a fixed order-4 Kneser-Ney window shortens the effective lookback horizon from 3 glyphs to 2 glyphs. Per Section 3.3.2 of the preregistration, raw `Delta <= 0` is anti-conservative for 1-to-2 splits on Voynich, so candidates must be judged strictly against the **frequency-matched random 1-to-2 / 4-tuple recarving null** (which undergoes the identical window shift).
   - **Core `s` and `sh` Carvings Against Matched Nulls (Bifolium-Blocked 5-Fold CV, `f2r` Quarantined):**
     - `S_SUF` (`s -> e + P_s`): `Delta_LR = -0.00169 bits/word` vs exhaustive `2x` null `-0.00466 ± 0.00258` (`z = +1.15`, `p_emp = 0.9167`) and `3x` null `-0.00258 ± 0.00202` (`z = +0.44`, `p_emp = 0.6087`, `p_holm = 1.0000`) — **Not supported** (performs worse than average random 1-to-2 splits).
     - `S_PRE` (`s -> P_s + e`): `Delta_LR = -0.00084 bits/word` (`2x` `z = +1.56`, `p_emp = 0.9583`; `3x` `z = +0.88`, `p_holm = 1.0000`; Hand 1 `+0.00017`, Hand 2 `+0.00005`) — **Not supported**.
     - `BOTH_SHARED_SUF` (`s -> e + P_plume`, `sh -> ch + P_plume`): `Delta_LR = -0.00946 bits/word` vs 100-draw 4-tuple null `-0.00745 ± 0.00384` (`z = -0.52`, `p_emp = 0.2871`, `p_holm = 0.9756`), and **loses to separate modifiers `BOTH_SEP_SUF`** (`-0.00946` vs `-0.00961`, difference `+0.00015 bits/word`) — **Not supported**.
     - `BOTH_SHARED_PRE` (`s -> P_plume + e`, `sh -> P_plume + ch`): `Delta_LR = -0.01238 bits/word` vs 4-tuple null `-0.00744 ± 0.00353` (`3x` `z = -1.40`, `p_emp = 0.1089`, `p_holm = 0.5446`; `2x` `z = -1.88`, `p_emp = 0.0396`, `p_holm > 0.30`), missing both Holm (`< 0.05`) and the shared-`P` specificity gate (`z <= -2.0`) — **Not supported**.
   - **Bidirectional `L->R` vs `R->L` Invariance (Wave-3 Proposal C Arm 2):** Reversing word unit sequences (`R->L`) yields virtually identical base code length (`11.63279` `R->L` vs `11.63380` `L->R`) and candidate `Delta`s (`|Delta_LR - Delta_RL| <= 0.00088 bits/word` across all 14 candidates), ruling out directional Kneser-Ney bias.
   - **Secondary I2 Check (`IG_frame` & Conditional MI):** Comparing `P_plume` on `e` (`s`) vs `P_plume` on `ch` (`sh`) yields `IG_frame = 0.1303 bits` (`z = +43.33`), `MI(pos) = 0.2998 bits` (`z = +714.89`), and `MI(next) = 0.5289 bits` (`z = +491.09`), confirming that `s` and `sh` occupy fundamentally different distributional slots rather than sharing a context-free diacritic.

---

## 2. The project owner's Discovery and Verbatim Quotes (2026-11-22, `f2r`)

While inspecting folio `f2r` on 2026-11-22, the project owner identified EVA `s` as a two-part glyph composed of a `c`-curve (`e`/`c`) plus an added upper hook/plume, analogous to `sh` over the `ch` bench:

> [project hypothesis, see Research Questions in the ledger]

### Symbol-Ontology Reconciliation (`ADDENDUM111A` vs `PREREG117`)

To prevent symbol collision across concurrent rounds (`VOYNICH_PROVABLE_EVIDENCE_LEDGER.md` Row 46), the modifier labels are disambiguated as follows:

| Symbol ID | Round / Prereg | Base + Modifier Decomposition | Physical / Graphical Feature |
|---|---|---|---|
| `P_plume` | Round 111 Addendum A | `sh = ch + P_plume`, candidate `s = e/c + P_plume` | Upper rising hook / plume above x-height top `T` |
| `P_dloop` | Round 117 (`PREREG117`) | `d = c + P_dloop` (`8`-shape) | Right-hand closed upper/mid loop on `d` |
| `r_arch` | Round 117 (`PREREG117`) | `r = e + r_arch` (`2`-shape) | Forward top arch / hook on `r` |
| `y_hook` | Round 117 (`PREREG117`) | `y = e + y_hook` (`9`-shape) | Right closing curve + descender tail on `y` |

---

## 3. Part 1 — Controls and Plume Checks 1–3 (`results111/addendum111a_plumes.json`)

### 3.1 Plume Check 1 Mandatory Controls & Gemini Precheck Fix Verification

All three preregistered Plume Check 1 controls passed before any Voynich `s` vs `sh` comparison was interpreted:

| Control | Dataset / Comparison | `n_A` vs `n_B` | Observed `L2` | Null Mean ± SD | `z` / Rate | `p` | Gate | Status |
|---|---|---:|---:|---:|---:|---:|---|---|
| **Positive Control A (Synthetic)** | Frozen `1114_synth` quill `plume` vs `bar` | 80 vs 80 | `5.0651` | `1.1355 ± 0.1809` | `z = +21.722` | `0.0020` | `p < 0.05` | **PASS** |
| **Positive Control B (Real Strokes)** | Clean Voynich `sh` upper plume vs `ch` bench top (`f2r` excluded) | 436 vs 1,480 | `2.5672` | `0.6210 ± 0.0737` | `z = +26.410` | `0.0020` | `p < 0.05` | **PASS** |
| **Negative Control (Within-Page Split)** | 30 seeded 50/50 within-page splits of clean `sh` plumes | ~218 vs ~218 | — | `p` quantiles `[0.155, 0.490, 0.863]` | `FPR = 0.0667` (2/30) | — | `FPR <= 0.10` | **PASS** |

- **Verification of Gemini Pass-4 Precheck Fix #2 (Cross-Hand Transfer under Skewed Type Proportions):** When Hand A (`80%` plume / `20%` bar) and Hand B (`20%` plume / `80%` bar) have different mixes of the exact same two mark types, independent within-hand z-scoring collapses cross-hand transfer ARI to **`0.0000`**, whereas standardizing Hand B with Hand A's mean and SD restores cross-hand transfer ARI to **`1.0000`**. (Note: even after reducing M1 from 12-D full-covariance to 4-D PCA + diagonal covariance, uncalibrated Gaussian mixtures still split curved single-type synthetic plumes to `k = 3` with `Ashman D = 6.48`, confirming why Round 111's continuous centroid-distance permutation test is used here rather than uncalibrated GMM cluster counts.)

### 3.2 Plume Check 1: `s` Hook vs `sh` Plume Geometry, Curl, Attachment, and Relative Distance

 across the 88 traced aligned pages (`params_hash 10992b2b48927b24`, `f2r` quarantined; `8,988` total aligned records across `s, sh, ch, e, r, y`, `6,363` `data112`-clean records with no interlinear intrusion):

#### Table 3.2A — Extractor Mark Rates, Attachment, and `plume_shape` Classes (`data112`-Clean, `f2r` Quarantined)

| Unit | Clean `n` | Above-`T` Rate (Std `lib111`) | Above-`T` Rate (Gemini Hardened) | Above-`T` Attached Rate | Inflection-Hook `n` | Multi-Component (`>= 2` comps) Rate | Inflection `plume_shape` (`arc` / `two` / `tick`) | Above-`T` `plume_shape` (`arc` / `two` / `tick`) |
|---|---:|---:|---:|---:|---:|---:|---|---|
| `s` | 221 | **0.8733** (`193`) | **0.8824** (`195`) | **0.9223** | 212 | **0.6274** | `110` (`51.9%`) / `85` (`40.1%`) / `17` (`8.0%`) | `117` / `41` / `35` |
| `sh` | 452 | **0.8496** (`384`) | **0.8518** (`385`) | **0.8620** | 436 | **0.8761** | `204` (`46.8%`) / `129` (`29.6%`) / `103` (`23.6%`) | `203` / `143` / `38` |
| `r` | 905 | **0.9260** (`838`) | **0.9315** (`843`) | **0.9475** | 895 | **0.5888** | `514` (`57.4%`) / `303` (`33.9%`) / `78` (`8.7%`) | `571` / `158` / `109` |
| `y` | 2,107 | 0.2810 (`592`) | 0.2895 (`610`) | 0.6149 | 1,927 | 0.4754 | `977` (`50.7%`) / `619` (`32.1%`) / `331` (`17.2%`) | `320` / `115` / `157` |
| `ch` | 1,574 | 0.2522 (`397`) | 0.2662 (`419`) | 0.5441 | 1,480 | 0.5243 | `741` (`50.1%`) / `142` (`9.6%`) / `597` (`40.3%`) | `205` / `60` / `132` |
| `e` | 1,104 | 0.2002 (`221`) | 0.2083 (`230`) | 0.3394 | 906 | 0.4327 | `290` (`32.0%`) / `68` (`7.5%`) / `548` (`60.5%`) | `130` / `29` / `62` |

#### Table 3.2B — Direct `s` vs `sh` Multivariate Centroid Distance (Hands 1 & 2, `page x hand x word_pos` Stratified Null)

| Extractor Mode | `n_s` vs `n_sh` | Observed `L2` | Null Mean ± SD | `z_diff` | `p_diff` | Top Holm-Significant Feature Differences (`s - sh`, z-scored) |
|---|---:|---:|---:|---:|---:|---|
| **Inflection Hook (Stroke-Length Normalized)** | 190 vs 402 | **1.7380** | `1.2937 ± 0.0758` | **+5.863** | **0.0010** | `dy_end_L` `+0.860` (`z=+10.53`, `p_holm=0.0`), `turn_rad` `+0.765` (`z=+9.94`, `p_holm=0.0`), `dx_end_L` `-0.700` (`z=-9.01`, `p_holm=0.0`), `curl_total` `+0.538` (`z=+6.49`, `p_holm=0.0`), `span_w_L` `-0.507` (`z=-6.14`, `p_holm=0.0`), `straight` `-0.475` (`z=-5.98`, `p_holm=0.0`), `pen_w_xh` `-0.427` (`z=-5.34`, `p_holm=0.0`) |
| **Above-`T` Extractor (`lib111.extract`)** | 174 vs 353 | **1.5046** | `1.0499 ± 0.0673` | **+6.756** | **0.0010** | `width` `+0.624` (`z=+7.03`, `p_holm=0.0`), `base_x` `+0.631` (`z=+6.65`, `p_holm=0.0`), `low_h` `-0.529` (`z=-6.15`, `p_holm=0.0`), `straight` `+0.534` (`z=+6.08`, `p_holm=0.0`) |

- Note on matched features: On the stroke-length-normalized inflection hook, `s` and `sh` do **not** differ significantly in total hook stroke length (`log_len_xh` diff `-0.0939`, `z = -1.13`, `p_holm = 0.8734`), peak height above `T` (`top_h_xh` diff `-0.1133`, `z = -1.36`, `p_holm = 0.8734`), vertical span (`span_h_L` diff `+0.0314`, `z = +0.38`, `p_holm = 0.8734`), or post-apex length/drop (`after_len_L` `p_holm = 0.8734`, `after_drop_L` `p_holm = 0.6408`). They differ in **curl and horizontal orientation** (`s` curls more tightly and terminates lower/leftward into the `c`-curve, whereas `sh` leans further right across the wide two-`c` bench).

#### Table 3.2C — Relative-Distance Test (`d(s, sh)` vs `d(sh, r_arch)` and `d(sh, y_hook)`, 1,000 Bootstrap Resamples)

| Pair / Contrast | Centroid Distance `L2` | 95% Bootstrap CI | Contrast `Delta` | One-Sided `p` | Interpretation |
|---|---:|---|---:|---:|---|
| `d(s_hook, sh_plume)` | **1.6067** | `[1.4107, 1.8543]` | — | — | Target `s` vs `sh` upper-hook distance |
| `d(sh_plume, r_arch)` | **1.9065** | `[1.7671, 2.0617]` | `d(s,sh) - d(sh,r) = -0.2998` | **0.0030** | `s` hook is significantly closer to `sh` plume than `sh` is to `r_arch` |
| `d(sh_plume, y_hook)` | **2.6457** | `[2.5391, 2.7797]` | `d(s,sh) - d(sh,y) = -1.0389` | **0.0010** | `s` hook is significantly closer to `sh` plume than `sh` is to `y_hook` |
| `d(s_hook, r_arch)` | **0.7748** | — | — | — | `s` and `r` share the closest upper-arch morphology (`2`-shape family) |
| `d(s_hook, y_hook)` | **2.8303** | — | — | — | `y` descender-tail hook is furthest from `s` |

### 3.3 Plume Check 2: `s`↔`e` and `s`↔`c` Twin Rate vs `sh`↔`ch` Anchor

*(Disclosed note: `s`↔`e` on Corpus `10b` is marked non-blind/exploratory per `VOYNICH_PROVABLE_EVIDENCE_LEDGER.md` Row 46 because `e -> s` was screened in `PREREG117` Section 3; `f2r` is quarantined in the primary rows and `GC2a-n` v101 provides independent replication.)*

| Corpus / Split | Ordered Pair `(X, Y)` | `n_X` / `n_Y` Tokens | `X` Word Types (`n_twins`) | Twin Rate | Null Mean ± SD (`n_pairs`) | Twin `p_emp` (`p_holm`) | Word-Initial Excess `P(init\|X) - P(init\|Y)` | Remainder Diff (units) |
|---|---|---:|---:|---:|---|---:|---:|---:|
| **10b (`f2r` quarantined)** | `sh`↔`ch` (anchor) | 4,251 / 7,994 | 1,169 (`472`) | **0.4038** | `0.0688 ± 0.0826` (`156`) | `0.0191` (`0.0573`) | `+0.0152` (`71.8%` vs `70.3%`) | `-0.0791` |
| **10b (`f2r` quarantined)** | **`s`↔`e` (target)** | 2,201 / 18,149 | 827 (`85`) | **0.1028** | `0.0982 ± 0.1234` (`342`) | `0.3120` (**`0.6239`**) | **`+0.5099`** (`51.6%` vs `0.6%`) | `-0.6362` |
| **10b (`f2r` quarantined)** | `r`↔`e` (comparison) | 6,556 / 18,149 | 1,662 (`29`) | `0.0174` | `0.0751 ± 0.0854` (`156`) | `0.6943` (`0.8535`) | `+0.0684` (`7.4%` vs `0.6%`) | `-1.5909` |
| **10b (Full 35,070 tokens)** | `sh`↔`ch` (anchor) | 4,265 / 8,015 | 1,170 (`472`) | **0.4034** | `0.0688 ± 0.0826` (`156`) | `0.0191` (`0.0573`) | `+0.0152` (`71.8%` vs `70.3%`) | `-0.0797` |
| **10b (Full 35,070 tokens)** | **`s`↔`e` (target)** | 2,214 / 18,165 | 830 (`85`) | **0.1024** | `0.0982 ± 0.1235` (`342`) | `0.3120` (**`0.6239`**) | **`+0.5105`** (`51.6%` vs `0.6%`) | `-0.6339` |
| **v101 `GC2a-n` (`f2r` excl.)** | `2`↔`1` (`sh`↔`ch` anchor) | 3,317 / 10,936 | 1,087 (`550`) | **0.5060** | `0.0858 ± 0.1108` (`342`) | `0.0058` (**`0.0175`**) | `+0.1607` (`73.8%` vs `57.7%`) | `+0.0067` |
| **v101 `GC2a-n` (`f2r` excl.)** | **`s`↔`c` (`s`↔`e` target)** | 2,641 / 13,598 | 1,049 (`82`) | **0.0782** | `0.0825 ± 0.1118` (`380`) | `0.3202` (**`0.6404`**) | **`+0.4812`** (`49.1%` vs `1.0%`) | `-0.9081` |
| **v101 `GC2a-n` (`f2r` excl.)** | `2`↔`c` (`sh`↔`e` cross) | 3,317 / 13,598 | 1,087 (`179`) | `0.1647` | `0.0869 ± 0.1096` (`342`) | `0.1574` (`0.3149`) | `+0.7285` (`73.8%` vs `1.0%`) | `+0.5744` |

### 3.4 Plume Check 3: Word-Initial `s` (`2aiin`-Type Words) and `f2r` Hygiene / Diagonal-Intrusion Audit

#### Table 3.4A — Word-Initial `s` vs Medial/Final `s` Across Aligned Clean Pages (`f2r` Quarantined)

| Subset | Clean `n` (`n_traced`) | Above-`T` Mark Rate | Multi-Component (`c` + hook, `>= 2` comps) | Single Open `2`-Stroke (`1` comp) | Right-Bridging into Following Glyph (`a`/`o`) | `plume_shape` (`two` / `arc` / `tick`) | v101 Code Correspondence |
|---|---:|---:|---:|---:|---:|---|---|
| **Word-initial `s` (all)** | 55 (`52`) | `0.8000` | **0.5769** (`30/52`) | `0.4231` (`22/52`) | **0.1346** (`7/52`) | `28` (`53.8%`) / `17` (`32.7%`) / `7` (`13.5%`) | `s`: 36, `t`: 2, `a`: 1 (`2`: `0.0%`) |
| **`saiin` / `2aiin` family (`s` before `a`/`o`)** | 44 (`42`) | `0.7955` | **0.5952** (`25/42`) | `0.4048` (`17/42`) | **0.1429** (`6/42`) | `24` (`57.1%`) / `11` (`26.2%`) / `7` (`16.7%`) | `s`: 28, `t`: 2, `a`: 1 (`2`: `0.0%`) |
| **Word-medial / final `s`** | 109 (`107`) | `0.9083` | **0.6636** (`71/107`) | `0.3364` (`36/107`) | **0.0467** (`5/107`) | `37` (`34.6%`) / `62` (`57.9%`) / `8` (`7.5%`) | `s`: 59, `y`: 2 (`2`: `0.0%`) |

- Note on v101 transliteration code `"2"`: In `GC2a-n` (v101), character `"2"` is the v101 code for **EVA `sh`** (`551 / 706 = 78.0%` of paired `sh` occurrences, and `100%` of clean `sh` on `f2r`), whereas EVA `s` is transcribed in v101 as `"s"` (`95 / 100` paired occurrences; `"2"` share at EVA `s` = `0.0%`). Word-initial `s` bridges into the following `a`/`o` nearly 3x as often as medial/final `s` (`13.46%` vs `4.67%`) and carries a `two`-shaped curl in `53.8%` of instances (`57.1%` in `saiin`-family words) vs `34.6%` in medial/final position (`L2 = 1.3746`, `z = +3.831`, `p = 0.001`).

#### Table 3.4B — Folio `f2r` Hygiene (`data112`) and Interlinear Diagonal-Stroke Intrusion Audit

| `f2r` Unit | Total `n` | Strictly `CLEAN` (`no_intr`) | Flagged (`h112` or `comp_top` Intrusion) | `data112` Drop Labels on `f2r` | `comp_top < T - 1.5 xh` Interlinear Intrusion | `CLEAN` Multi-Comp Rate | `CLEAN` Above-`T` Rate | Flagged Multi-Comp Rate | Flagged Above-`T` Rate |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| **`s`** | 13 | **5** | **8** | `MERGED: 4, AMBIGUOUS: 3, INTRUSION: 3, DRAWING: 2` | 1 (`f2r:1` `ckholsy`) | **1.0000** (`5/5`) | **1.0000** (`5/5`) | `1.0000` (`7/7` traced) | `0.8750` (`7/8`) |
| **`sh`** | 14 | **5** | **9** | `MERGED: 9, INTRUSION: 3` | 0 | **1.0000** (`5/5`) | **0.8000** (`4/5`) | `1.0000` (`9/9`) | `1.0000` (`9/9`) |
| **`ch`** | 27 | **15** | **12** | `MERGED: 9, INTRUSION: 4, AMBIGUOUS: 2` | 1 | `0.8667` (`13/15`) | `0.2667` (`4/15`) | `1.0000` (`12/12`) | `0.5833` (`7/12`) |
| **`e`** | 16 | **8** | **8** | `MERGED: 7, AMBIGUOUS: 5, INTRUSION: 1` | 0 | `0.8750` (`7/8`) | `0.1250` (`1/8`) | `1.0000` (`8/8`) | `0.3750` (`3/8`) |
| **`c`** | 2 | **1** | **1** | `MERGED: 1, AMBIGUOUS: 1` | 0 | `1.0000` (`1/1`) | `0.0000` (`0/1`) | `1.0000` (`1/1`) | `1.0000` (`1/1`) |
| **`r`** | 13 | **8** | **5** | `AMBIGUOUS: 3, INTRUSION: 2, MERGED: 2` | 0 | `1.0000` (`8/8`) | `1.0000` (`8/8`) | `1.0000` (`5/5`) | `0.8000` (`4/5`) |
| **`y`** | 48 | **28** | **20** | `MERGED: 12, AMBIGUOUS: 9, INTRUSION: 3, DRAWING: 2` | 0 | `0.9286` (`26/28`) | `0.3571` (`10/28`) | `0.9500` (`19/20`) | `0.5000` (`10/20`) |

- **Complete `f2r` `s` Instance Ledger (`n = 13`, see contact sheet `results111/addendum111a/f2r_s_sh_contact_sheet.png`):**
  - **5 Strictly `CLEAN` `f2r` `s` instances (0 interlinear intrusion):** `f2r:6` `saiin` (initial, `3` comps, `arc`), `f2r:6` `sor` (initial, `6` comps, `arc`), `f2r:9` `dls` (final, `5` comps, `two`), `f2r:11` `olsaiin` (medial, `5` comps, `two`), `f2r:12` `saiin` (initial, `5` comps, `arc`). Every single one (`5 / 5 = 100%`) traces as multiple components (`c`-curve base + upper hook above `T`).
  - **8 Flagged `f2r` `s` instances:** `f2r:1` `ckholsy` (`MERGED` + `intrusion_above=True`), `f2r:2` `s` (`INTRUSION`), `f2r:4` `dals` (`INTRUSION, MERGED, DRAWING`), `f2r:8` `s` (`MERGED, SPLIT`), `f2r:9` `so` (`DRAWING, SPLIT`), `f2r:9` `daiisol` (`AMBIGUOUS, MERGED, DAMAGED`), `f2r:10` `saiin` (`AMBIGUOUS, DAMAGED`), `f2r:12` `sal` (`AMBIGUOUS, INTRUSION`).

---

## 4. Part 2 — Round 102 I1 & I2 Carving Test (`results111/addendum111a_carving.json`)

### 4.1 Mandatory Positive and Negative Controls (`Section 3.3`)

| Control | Dataset | Base `bits/word` | True Shared `Delta` | Separate `Delta` | Wrong-Base `Delta` | Null `Delta` Mean ± SD (`n`) | `z` (`p_emp` / `p_norm`) | Gate Criterion | Status |
|---|---|---:|---:|---:|---:|---|---:|---|---|
| **Positive Control (Separable Diacritic `e_caud`, `a_bar`)** | `latin_bede` (`34,873` w) | `14.76029` | `+0.02080` | `+0.02054` | `+0.02754` | `+0.08350 ± 0.04352` (`35`) | `z = -1.441` (`0.0556` / `0.0749`) | `Delta <= 0` & `z <= -3` | **FAIL** |
| **Positive Control (Separable Diacritic `e_caud`, `a_bar`)** | `latin_caesar` (`34,873` w) | `13.35805` | `+0.01303` | `+0.01330` | `+0.01735` | `+0.06141 ± 0.02325` (`35`) | `z = -2.081` (`0.0278` / `0.0187`) | `Delta <= 0` & `z <= -3` | **FAIL** (beats null `p=0.019` & wrong base, but `Delta > 0`) |
| **Negative Control (35 Random 1-to-2 Splits)** | `latin_bede` undistorted | `14.78256` | — | — | — | `+0.08835 ± 0.06031` (`min +0.01299`) | `100.0%` `Delta > 0` (`FPR = 0.0000`) | `>= 90%` `Delta > 0` (`FPR <= 0.10`) | **PASS** |
| **Negative Control (35 Random 1-to-2 Splits)** | `voynich_10b` (`f2r` excl.) | `11.63380` | — | — | — | `-0.00419 ± 0.00376` (`min -0.01478`) | `2.86%` `Delta > 0` (`FPR = 0.9714`) | `>= 90%` `Delta > 0` (`FPR <= 0.10`) | **FAIL (I1 `Delta <= 0` anti-conservative on Voynich)** |

- **Why the I1 Negative Control Failed on Voynich `10b` (and Why `Delta <= 0` Alone Cannot Certify a 1-to-2 Split):** In `lib102.py`, `WordModel` combines a Witten-Bell lexical memory with an **order-4 interpolated Kneser-Ney (`D = 0.75`) unit n-gram model** (`3`-unit left context window). Because every candidate carving is a deterministic 100%-lossless bijection (`35,070 / 35,070 = 100.0%` verified round-trip across all 14 candidates), the lexical component is invariant; only unseen held-out words scored by the order-4 unit Kneser-Ney model change. When a 1-unit glyph `X` is expanded into 2 units `(A, P*)`, that single glyph now occupies **2 of the 3 context slots** in the order-4 Kneser-Ney history window, shortening the effective lookback horizon on the following glyph from 3 original glyphs to 2 original glyphs. On Latin prose (`latin_bede`, `latin_caesar`), losing the 3rd-letter lookback hurts prediction (`+0.013` to `+0.088 bits/word`), whereas on Voynich `10b` (where predictive information is concentrated in immediately adjacent slot transitions), shortening the lookback horizon reduces 4-gram sparsity on `97.14%` (`34 / 35`) of random 1-to-2 splits (`mean_delta = -0.00419 bits/word`).
- **Consequence under Section 3.3.2:** Raw `Delta <= 0` is anti-conservative on Voynich 1-to-2 splits. Every candidate must therefore be evaluated against its **matched random 1-to-2 / 4-tuple recarving null** (which experiences the exact same token-length expansion).

### 4.2 Primary Voynich Carving Table (`B0`, `f2r` Quarantined, Bifolium-Blocked 5-Fold CV, `n = 34,969` Tokens)

Base `B0` held-out code length: **`11.63380 bits/word` (`L->R`)** | **`11.63279 bits/word` (`R->L`)** (Hand 1: `12.19143`, Hand 2: `10.74169`, Hand 3: `11.80332`). Every candidate is verified 100.0% lossless (`35,070 / 35,070` words).

| Candidate ID | Carving Rule | `L->R` `bits/w` | `Delta_LR` | `R->L` `Delta_RL` | `LR - RL` | Exhaustive `2x` Null Mean ± SD (`n`) | `2x` `z` (`p_emp`) | Matched `3x` Null Mean ± SD (`n`) | `3x` `z` (`p_emp`) | Holm `p_emp` (`p_norm`) | Hand 1 / 2 / 3 `Delta` | Call (vs Matched Null) |
|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|---|---|
| **`S_SUF`** | `s -> e + P_s` | `11.63211` | `-0.00169` | `-0.00163` | `-0.00006` | `-0.00466 ± 0.00258` (`23`) | `+1.152` (`0.9167`) | `-0.00258 ± 0.00202` (`45`) | `+0.443` (`0.6087`) | `1.0000` (`1.0000`) | `-0.0019 / -0.0018 / -0.0007` | **Not supported** |
| **`S_PRE`** | `s -> P_s + e` | `11.63296` | `-0.00084` | `-0.00077` | `-0.00007` | `-0.00425 ± 0.00219` (`23`) | `+1.555` (`0.9583`) | `-0.00255 ± 0.00195` (`45`) | `+0.879` (`0.8913`) | `1.0000` (`1.0000`) | `+0.0002 / +0.0001 / -0.0042` | **Not supported** |
| **`SH_SUF`** | `sh -> ch + P_sh` | `11.62580` | `-0.00800` | `-0.00848` | `+0.00047` | `-0.00337 ± 0.00242` (`70`) | `-1.913` (`0.0423`) | `-0.00382 ± 0.00272` (`45`) | `-1.538` (`0.0870`) | `0.5217` (`0.4346`) | `-0.0107 / -0.0085 / -0.0043` | **Not supported** |
| **`SH_PRE`** | `sh -> P_sh + ch` | `11.62343` | `-0.01037` | `-0.01125` | `+0.00088` | `-0.00334 ± 0.00223` (`70`) | `-3.157` (`0.0141`) | `-0.00475 ± 0.00284` (`45`) | `-1.979` (`0.0652`) | `0.5217` (`0.1912`) | `-0.0134 / -0.0110 / -0.0064` | **Not supported** |
| **`BOTH_SHARED_SUF`** | `s -> e + P_plume`, `sh -> ch + P_plume` | `11.62434` | `-0.00946` | `-0.00979` | `+0.00033` | `-0.00743 ± 0.00326` (`100`) | `-0.624` (`0.2574`) | `-0.00745 ± 0.00384` (`100`) | `-0.523` (`0.2871`) | `0.9756` (`0.9014`) | `-0.0111 / -0.0088 / -0.0075` | **Not supported** |
| **`BOTH_SHARED_PRE`** | `s -> P_plume + e`, `sh -> P_plume + ch` | `11.62142` | `-0.01238` | `-0.01276` | `+0.00038` | `-0.00709 ± 0.00281` (`100`) | `-1.879` (`0.0396`) | `-0.00744 ± 0.00353` (`100`) | `-1.402` (`0.1089`) | `0.5446` (`0.4386`) | `-0.0150 / -0.0101 / -0.0120` | **Not supported** |
| **`BOTH_SEP_SUF`** | `s -> e + P_e`, `sh -> ch + P_ch` | `11.62419` | `-0.00961` | `-0.00995` | `+0.00034` | `-0.00743 ± 0.00326` (`100`) | `-0.670` (`0.2277`) | `-0.00656 ± 0.00389` (`40`) | `-0.786` (`0.2439`) | `0.9756` (`0.8643`) | `-0.0121 / -0.0100 / -0.0054` | **Not supported** |
| **`BOTH_SEP_PRE`** | `s -> P_e + e`, `sh -> P_ch + ch` | `11.62252` | `-0.01129` | `-0.01202` | `+0.00073` | `-0.00709 ± 0.00281` (`100`) | `-1.490` (`0.0792`) | `-0.00707 ± 0.00290` (`40`) | `-1.453` (`0.0732`) | `0.5217` (`0.4386`) | `-0.0131 / -0.0104 / -0.0110` | **Not supported** |
| **`EXT_ROOF_SUF`** | `BOTH_SHARED_SUF` + `cth/ckh/cph/cfh -> c_roof + t/k/p/f + h_bench` | `11.61445` | `-0.01935` | `-0.01931` | `-0.00004` | *(2-glyph null: `-0.00743`)* | `-3.654` (`0.0099`) | *(2-glyph null: `-0.00745`)* | `-3.096` (`0.0099`) | `0.1386` (`0.0108`) | `-0.0277 / -0.0143 / -0.0153` | Withheld (6-glyph split vs 2-glyph null; I1 gate failed) |
| **`EXT_ROOF_PRE`** | `BOTH_SHARED_PRE` + `ROOF_MAP` | `11.61155` | `-0.02225` | `-0.02226` | `+0.00001` | *(2-glyph null: `-0.00709`)* | `-5.389` (`0.0099`) | *(2-glyph null: `-0.00744`)* | `-4.200` (`0.0099`) | `0.1386` (`0.0002`) | `-0.0318 / -0.0151 / -0.0197` | Withheld (6-glyph split vs 2-glyph null; I1 gate failed) |
| **`EXT_BENT_SUF`** | `BOTH_SHARED_SUF` + `p/f/cph/cfh -> t/k/cth/ckh + B_bent` | `11.61811` | `-0.01570` | `-0.01593` | `+0.00023` | *(2-glyph null: `-0.00743`)* | `-2.533` (`0.0297`) | *(2-glyph null: `-0.00745`)* | `-2.144` (`0.0396`) | `0.3564` (`0.1441`) | `-0.0214 / -0.0149 / -0.0102` | **Not supported** |
| **`EXT_BENT_PRE`** | `BOTH_SHARED_PRE` + `BENT_PRE` | `11.61577` | `-0.01803` | `-0.01863` | `+0.00059` | *(2-glyph null: `-0.00709`)* | `-3.888` (`0.0099`) | *(2-glyph null: `-0.00744`)* | `-3.004` (`0.0099`) | `0.1386` (`0.0133`) | `-0.0237 / -0.0165 / -0.0148` | Withheld (6-glyph split vs 2-glyph null; I1 gate failed) |
| **`EXT_ALL_SUF`** | `BOTH_SHARED_SUF` + `ROOF_MAP` + `BENT_SUF` | `11.61004` | `-0.02376` | `-0.02377` | `+0.00001` | *(2-glyph null: `-0.00743`)* | `-5.003` (`0.0099`) | *(2-glyph null: `-0.00745`)* | `-4.242` (`0.0099`) | `0.1386` (`0.0001`) | `-0.0338 / -0.0191 / -0.0188` | Withheld (8-glyph split vs 2-glyph null; I1 gate failed) |
| **`EXT_ALL_PRE`** | `BOTH_SHARED_PRE` + `ROOF_MAP` + `BENT_PRE` | `11.60887` | `-0.02493` | `-0.02518` | `+0.00025` | *(2-glyph null: `-0.00709`)* | `-6.341` (`0.0099`) | *(2-glyph null: `-0.00744`)* | `-4.959` (`0.0099`) | `0.1386` (`0.0000`) | `-0.0371 / -0.0197 / -0.0198` | Withheld (8-glyph split vs 2-glyph null; I1 gate failed) |

- **Replications across Page-Level CV, Full Corpus `10b` (35,070 tokens), and Base `B1` (`results111/addendum111a_carving.json`):**
  - Under `PREREG102` page-level 5-fold CV (`seed = 102`), full `10b` (`35,070` tokens including `f2r`), and base `B1` (`11.61715 bits/word`), all core `s`/`sh` candidate deltas agree to within `0.0001–0.0005 bits/word` (`B1` `S_SUF = -0.00174`, `SH_SUF = -0.00807`, `BOTH_SHARED_SUF = -0.00956` vs `BOTH_SEP_SUF = -0.00949`).
  - Notice that the entire gain in `BOTH_SHARED_SUF` (`-0.00946`) is simply the additive sum of `SH_SUF` (`-0.00800`) + `S_SUF` (`-0.00169`) = `-0.00969` (in fact `0.00015 bits/word` worse than keeping `P_e` and `P_ch` separate in `BOTH_SEP_SUF = -0.00961`), showing **zero synergistic compression from sharing `P_plume` between `s` and `sh`**.

### 4.3 Secondary I2 Distinction Check (`IG_frame` and Feature Conditional MI)

| Distinction Tested | Instances `n` | Label Split | `IG_frame` (bits) | `IG_frame` Null Mean ± SD (`z`) | `MI(pos)` (`z`) | `MI(next)` (`z`) | `MI(prev)` (`z`) | `MI(li)` (`z`) | `MI(pf)` (`z`) |
|---|---:|---|---:|---|---:|---:|---:|---:|---:|
| **`s` vs `e` (`P_plume` on `e`)** | 20,350 | `s`: 2,201 / `e`: 18,149 | **+0.01525** | `-0.03097 ± 0.00345` (`z = +13.38`) | **0.3591** (`+1161.4`) | **0.2800** (`+469.9`) | **0.3010** (`+648.8`) | 0.0110 (`+213.9`) | 0.0001 (`+1.03`) |
| **`sh` vs `ch` (`P_plume` on `ch`)** | 12,245 | `sh`: 4,251 / `ch`: 7,994 | **+0.01579** | `-0.03004 ± 0.00356` (`z = +12.86`) | 0.0012 (`+8.1`) | 0.0141 (`+23.3`) | **0.0680** (`+131.1`) | 0.0086 (`+115.3`) | 0.0167 (`+109.0`) |
| **`s` vs `sh` (Host of `P_plume`)** | 6,452 | `s`: 2,201 / `sh`: 4,251 | **+0.13030** | `-0.02833 ± 0.00366` (`z = +43.33`) | **0.2998** (`+714.9`) | **0.5289** (`+491.1`) | **0.1963** (`+190.7`) | 0.0117 (`+97.3`) | 0.0083 (`+34.9`) |

- **Interpretation of I2:** In `sh` vs `ch`, `MI(pos)` is tiny (`0.0012 bits`) because both `sh` (`71.8%` initial) and `ch` (`70.3%` initial) share the exact same word-initial bench slot and swap freely within the same word frames (`40.38%` twin rate). In `s` vs `e`, `MI(pos)` is **300x larger (`0.3591 bits`, `z = +1161.4`)** because `s` is predominantly word-initial/final (`51.6%` initial) while `e` is overwhelmingly word-medial (`0.6%` initial), and `s` vs `sh` carries `0.5289 bits` of information about the following glyph (`s` before `aiin`/`o`/`y`, `sh` before `e`/`o`/`d`/`k`).

---

## 5. Deviations from `ADDENDUM111A_S_HOOK_CARVING.md`

All deviations were implemented to resolve the three pre-run methodological blockers in `docs/ledger/VOYNICH_PROVABLE_EVIDENCE_LEDGER.md` (Rows 46–48) and Gemini's Pass-4 precheck review (`docs/review/gemini_pass4_precheck_r111_2026-11-23.md`):

1. **`D_111A_1` (Homogeneous v2.3.1 Stroketrace Page Traces + Direct `data112` `f2r` Audit):** Because the completed stroketrace v2 book run on disk (`var/stroketrace_v2/stage/results96/stroketrace/pages/*.json`) uses the homogeneous v2.3.1 parameter hash `10992b2b48927b24` across all 90 Round-22 aligned pages (and `f2r`), `1119_s_hook_plumes.py` accepts `10992b2b48927b24` alongside `d9231624deddf535`. Because `f2r` was not in Round 22's 90-page subset (`recs.pkl`), `f2r`'s 394 glyph instances (`13` `s`, `14` `sh`, `27` `ch`, `16` `e`, `2` `c`, `13` `r`, `48` `y`) were loaded directly from `data112/glyph_instances.jsonl.gz` + `f2r.json` using the deskewed frame (`theta = 0.008727`, `ty = 25.4831`) from `data96v2/line_zl/line_zl_map.v1.json`.
2. **`D_111A_2` (Dual Inflection-Hook Extractor Normalized to Stroke Length + Relative-Distance Test):** To eliminate extractor circularity (slicing single-stroke `s` at `T`) and noisy Round-22 box-width normalization (`bw`), `1119_s_hook_plumes.py` adds `extract_inflection_hook()` (extracting upper stroke segments above `y' <= T + 0.45 xh` normalized to total hook stroke length `L_tot` and `xh`) and evaluates the relative-distance test `d(s, sh) < d(sh, r_arch)` and `d(s, sh) < d(sh, y_hook)` stratified by `page x hand x word_pos`.
3. **`D_111A_3` (Discovery Folio `f2r` Quarantine & `10b` Exploratory Disclosure):** Discovery folio `f2r` is quarantined from primary Plume Check 1, Plume Check 2, and Part 2 carving metrics (with full-corpus `10b` reported as a sensitivity check), and `s`↔`e` on `10b` is disclosed as non-blind/exploratory and replicated on `GC2a-n` (v101).
4. **`D_111A_4` (Exhaustive `2x` & `3x` Null Enumeration, Locked `EXT_ROOF`, Bifolium-Blocked 5-Fold CV, `L->R` vs `R->L` Mirror, and Removal of `0.001` Cushion):** In `1119b_s_hook_carving.py`, all 23 `s` and 70 `sh` pairs in the `2x` frequency pool are evaluated exhaustively alongside 45-pair `3x` pools and 100 shared-modifier 4-tuples; `EXT_ROOF` is locked to a 100%-lossless rule (`cth/ckh/cph/cfh -> c_roof + t/k/p/f + h_bench`); the `0.001 bits/word` cushion is dropped; and all candidates are scored under both bifolium-blocked 5-fold CV and page-level 5-fold CV in both `L->R` and `R->L` directions.

---

## 6. Limits

- **I1 1-to-2 Split Horizon Artifact:** Order-4 unit Kneser-Ney code length (`lib102.py`) systematically favors 1-to-2 unit expansions on short-range slot corpora like Voynich (`mean_delta = -0.00419 bits/word` on random splits) while penalizing them on natural-language prose (`+0.08835 bits/word` on Latin Bede). Consequently, raw `Delta <= 0` cannot be used without a matched token-expansion null; furthermore, multi-glyph extension candidates (`EXT_ROOF_*`, `EXT_BENT_*`, `EXT_ALL_*`) expand 6 to 8 glyphs simultaneously and therefore cannot be certified against a 2-glyph 4-tuple null.
- **Graphical vs. Distributional Separation:** While Plume Checks 1 and 3 confirm that EVA `s` is physically drawn with a multi-component `c`-curve + upper hook/arch (`d(s, r_arch) = 0.7748`, `d(s, sh) = 1.6067 < d(sh, r_arch) = 1.9065`), Plume Check 2 and Part 2 I1/I2 show that `s` does not function distributionally as an interchangeable accented `e` in the way `sh` functions as an accented `ch`.
