> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 111 report: the marks over the bench (census, controls, and status)

**Preregistration:** [`scripts111/PREREG111_BENCH_MARKS.md`](PREREG111_BENCH_MARKS.md) (merged PR #449).  
**Structural only:** no decipherment is claimed and no meaning is assigned to any mark or glyph.  
**State of this report:** compiled from the preserved Round 111 outputs on disk (`results111/census_summary.json`, `results111/codes_tables.json`, `results111/controls.json`, `scripts111/logs/*.log`) plus the CPU execution of `scripts111/1118_reference.py` (`results111/reference/reference_plume.json`). Intermediate pickle caches (`results111/work/`) are gitignored and absent in this worktree, and neither the blind validation gate (`1115_validation.py`) nor the Voynich clustering/behaviour run (`1116_analysis.py voynich`) or dashboard exports (`1117_outputs.py`) have been executed.

---

## 1. Verdict

**Preregistered C2/C3 verdict: Not decided (instrument) — "instrument can't tell".**

1. **Clustering controls failed (`results111/controls.json`).** Both clustering methods failed certification (`M1_certified: false`, `M2_certified: false`, `a1_pass: false`, `a2_pass: false`). Under `PREREG111_BENCH_MARKS.md` ("If both methods fail (b), or (a1) and (a2) both fail, the verdict is 'not decided (instrument)'"), neither M1 (Gaussian mixture + BIC against a single-Gaussian null) nor M2 (k-means + gap statistic on raster PCA) can distinguish one mark with continuous variation from multiple discrete mark types. Both methods over-split single-type controls (`b1`, `b1u`, and M1 on `b2`) and failed to recover the real LJS 174 eye-labelled forms (`a1`: `ari_m1 = 0.0659`, `ari_m2 = 0.0539` vs gate `>= 0.30`).
2. **C1 validation gate (`1115_validation.py`) was not run.** No blind two-pass validation sheets or labels (`results111/validation/`) exist yet, so the census mark rates below are **unvalidated by the C1 gate**.
3. **Census signal (`results111/census_summary.json`, 72-page snapshot, `n_records = 4081`):** Even before validation, the stroketrace v2 extractor strongly separates ZL `sh` (`507 / 619 = 0.8191`, 95% Wilson CI `[0.7868, 0.8474]`) from ZL `ch` (`447 / 1633 = 0.2737`, 95% Wilson CI `[0.2527, 0.2959]`), with `89.55%` (`454 / 507`) of detected `sh` marks attached to the bench/component.
4. **C2 Voynich clustering, C3 behaviour, and C4 outputs (`1116_analysis.py voynich`, `1117_outputs.py`) were not run.** With the clustering instrument uncertified, C2/C3 cannot decide whether `sh` comprises one sloppy mark or multiple distinct signs.
5. **Follow-up preregistration:** the project owner's 2026-11-22 f2r observation ([project hypothesis, see Research Questions in the ledger]) is preregistered separately in [`scripts111/ADDENDUM111A_S_HOOK_CARVING.md`](ADDENDUM111A_S_HOOK_CARVING.md) (not yet implemented or run).

---

## 2. The project owner's words (verbatim)

- **Round 111 framing (`PREREG111_BENCH_MARKS.md`):** [project hypothesis, see Research Questions in the ledger]
- **Reference plume (`1118_reference.py`, `results111/reference/reference_plume.json`):** [project hypothesis, see Research Questions in the ledger]

---

## 3. Census numbers and external code tables

### 3.1 Pipeline completion status (`logs/census.log`, `logs/census_loop.log`, `logs/trace6.log`)

- `1111_census.py` planned **5,664** records across **88** aligned pages after dropping **555** bench records via the line-identity check (`census.log`).
- `results111/census_summary.json` was written by `1111_census.py collect` after the `08:26:43` pass when **72 of 88** pages were finished (`n_records = 4081`, `n_pages = 72`).
- Subsequent passes (`census.log`, `census_loop.log`) and the six final page traces (`trace6.log`: `f87v`, `f93r`, `f93v`, `f96r`, `f112v`, `f115v`) completed all **88/88** pages by `11:57:43` (`done 88, waiting 0`), but `collect()` was not re-run after 88 pages and `results111/work/` is gitignored and absent from this worktree. All census numbers below come strictly from the verified 72-page `results111/census_summary.json`.

### 3.2 Mark rates and 95% Wilson intervals (`results111/census_summary.json`)

Extraction rules applied (`rule` in `census_summary.json`): `comp_top = 1.5`, `band_in = 0.2`, `band_x = 0.1`, `above = 0.15`, `xpad = 0.2`, `min_piece = 0.15`, `min_total = 0.3`, `g_above = 0.8` (with deviations D1 and D2).

| Unit | Mode | Marks | `n` | Mark rate | Wilson 95% CI |
|---|---|---:|---:|---:|---|
| `sh` | primary bench | 507 | 619 | **0.8191** | `[0.7868, 0.8474]` |
| `ch` | primary bench | 447 | 1,633 | **0.2737** | `[0.2527, 0.2959]` |
| `cth` | detached-only | 16 | 189 | 0.0847 | `[0.0528, 0.1331]` |
| `ckh` | detached-only | 10 | 105 | 0.0952 | `[0.0526, 0.1665]` |
| `cph` | detached-only | 2 | 33 | 0.0606 | `[0.0168, 0.1961]` |
| `cfh` | detached-only | 0 | 7 | 0.0000 | `[0.0000, 0.3543]` |
| `e` | comparison (bench rule) | 58 | 232 | 0.2500 | `[0.1987, 0.3095]` |
| `i` | comparison (bench rule) | 65 | 297 | 0.2189 | `[0.1756, 0.2693]` |
| `o` | comparison (bench rule) | 61 | 279 | 0.2186 | `[0.1741, 0.2708]` |
| `k` | comparison (gallows detached) | 139 | 270 | 0.5148 | `[0.4554, 0.5738]` |
| `t` | comparison (gallows detached) | 141 | 288 | 0.4896 | `[0.4324, 0.5471]` |
| `p` | comparison (gallows detached) | 16 | 98 | 0.1633 | `[0.1031, 0.2489]` |
| `f` | comparison (gallows detached) | 4 | 31 | 0.1290 | `[0.0513, 0.2885]` |
| **Total** | | **1,466** | **4,081** | **0.3592** | |

- **Position of `sh` marks (`position_sh`, `n = 507`):** `left = 137` (`27.0%`), `centre = 167` (`32.9%`), `right = 203` (`40.0%`).
- **Attachment of `sh` marks (`attached_sh`):** `454 / 507` (`89.55%` attached; `53 / 507 = 10.45%` detached).
- Note on comparison baseline: `ch` (`0.2737`) sits near `e` (`0.2500`), `i` (`0.2189`), and `o` (`0.2186`), indicating a ~22–27% background false-positive / neighbour-stroke / interline rate for the `bench`-mode extractor, whereas `sh` reaches `0.8191` (`+0.545` above `ch`). Detached-only `k` (`0.5148`) and `t` (`0.4896`) are high because the gallows top sits closer to the line above (`g_above = 0.8 xh`).

### 3.3 Mark rates by hand (`mark_rate_by_hand` in `results111/census_summary.json`)

Only hands 1, 2, and 5 appear in the 72-page summary (no hand 3 or hand 4 pages are present in those 72 pages).

| Unit | Hand 1 (`marks/n`, rate) | Hand 2 (`marks/n`, rate) | Hand 5 (`marks/n`, rate) |
|---|---|---|---|
| `sh` | `319/404` (`0.7896`) | `176/201` (`0.8756`) | `12/14` (`0.8571`) |
| `ch` | `317/1210` (`0.2620`) | `119/382` (`0.3115`) | `11/41` (`0.2683`) |
| `cth` | `13/163` (`0.0798`) | `1/20` (`0.0500`) | `2/6` (`0.3333`) |
| `ckh` | `2/55` (`0.0364`) | `6/47` (`0.1277`) | `2/3` (`0.6667`) |
| `cph` | `2/26` (`0.0769`) | `0/6` (`0.0000`) | `0/1` (`0.0000`) |
| `cfh` | `0/5` (`0.0000`) | `0/2` (`0.0000`) | — |
| `e` | `23/107` (`0.2150`) | `25/107` (`0.2336`) | `10/18` (`0.5556`) |
| `i` | `33/191` (`0.1728`) | `27/96` (`0.2812`) | `5/10` (`0.5000`) |
| `o` | `35/191` (`0.1832`) | `22/79` (`0.2785`) | `4/9` (`0.4444`) |
| `k` | `55/138` (`0.3986`) | `79/124` (`0.6371`) | `5/8` (`0.6250`) |
| `t` | `74/181` (`0.4088`) | `44/78` (`0.5641`) | `23/29` (`0.7931`) |
| `p` | `5/62` (`0.0806`) | `10/33` (`0.3030`) | `1/3` (`0.3333`) |
| `f` | `1/14` (`0.0714`) | `3/16` (`0.1875`) | `0/1` (`0.0000`) |

### 3.4 Line-identity check drops (`dropped_by_line_check` in `results111/census_summary.json`)

A total of **555** bench records across the 90 aligned pages failed the `line_zl_map.v1` line-identity check (`360` `far`, `195` `shifted`):

| Unit | `far` (> 0.35 pitch from nearest `ok` row) | `shifted` (nearest `ok` row is another ZL line) | Total dropped |
|---|---:|---:|---:|
| `ch` | 246 | 135 | 381 |
| `sh` | 71 | 39 | 110 |
| `cth` | 26 | 15 | 41 |
| `ckh` | 11 | 5 | 16 |
| `cph` | 4 | 0 | 4 |
| `cfh` | 1 | 1 | 2 |
| `@150` | 1 | 0 | 1 |
| **Total** | **360** | **195** | **555** |

### 3.5 External transliteration tables at ZL benches (`results111/codes_tables.json`)

Computed across all round-22 ZL lines on the 90 aligned pages (`1113_codes.py`):

- **v101 bench character set `B101`** (rate in ZL `ch`/`sh` words >= 5x rate in non-bench words, count >= 20): `["%", "+", "1", "2", "3", "5", "H", "K", "j"]`.
- **RF1b aligned at ZL benches (`rf1b_at_zl`):**
  - `ch`: `ch` = 3,147; `unpaired` = 12
  - `sh`: `sh` = 1,085; `unpaired` = 62
  - `cth`: `cth` = 370; `ckh` = 3; `unpaired` = 2
  - `cph`: `cph` = 70
  - `ckh`: `ckh` = 220; `cth` = 4; `unpaired` = 3
  - `cfh`: `cfh` = 22
  - `@150`: `unpaired` = 1
- **v101 (`GC2a-n`) aligned at ZL benches (`v101_at_zl`):**

| ZL unit | v101 code counts | Total |
|---|---|---:|
| `ch` | `"1"`: 2,004; `unpaired`: 1,141; `"2"`: 10; `"5"`: 4 | 3,159 |
| `sh` | `"2"`: 551; `unpaired`: 441; `"3"`: 73; `"5"`: 34; `"+"`: 23; `"%"`: 22; `"1"`: 2; `"K"`: 1 | 1,147 |
| `cth` | `"K"`: 255; `unpaired`: 118; `"H"`: 2 | 375 |
| `cph` | `unpaired`: 70 | 70 |
| `ckh` | `"H"`: 147; `unpaired`: 77; `"K"`: 3 | 227 |
| `cfh` | `unpaired`: 21; `"H"`: 1 | 22 |
| `@150` | `unpaired`: 1 | 1 |

Among the 706 paired ZL `sh` occurrences in v101, `"2"` accounts for `551` (`78.0%`) and four minority codes (`"3"`, `"5"`, `"+"`, `"%"`) account for `152` (`21.5%`). Whether those four v101 codes correspond to distinct mark shapes could not be tested because `1116_analysis.py voynich` (including `v101_shape.json`) was not run and the clustering instrument failed certification.

---

## 4. The validation gate (`1115_validation.py`)

**Status: Not run.**

- `results111/validation/` (`sample.json`, `pass_A_*.png`, `pass_B_*.png`, `labels_A.json`, `labels_B.json`, `validation.json`) does not exist.
- `1115_validation.py sample` requires `results111/work/census_all.pkl` (absent here), and `score` requires two independent blind passes (`labels_A.json`, `labels_B.json`).
- **Implication:** The C1 gate (`extractor-vs-consensus kappa >= 0.6` on presence, `attachment accuracy >= 0.75` on agreed marks) has not been evaluated. Consequently, the `ch` `0.2737` rate and `e`/`i`/`o` `0.219–0.250` rates are not yet partitioned into true marks vs alignment/neighbour/ascender artifacts.

---

## 5. The cluster test (`1116_analysis.py voynich`) and reference plume (`1118_reference.py`)

### 5.1 Voynich C2 clustering (`1116_analysis.py voynich`)

**Status: Not run.** `results111/clusters.json`, `results111/h112_filter.json`, `results111/v101_shape.json`, and `results111/work/types.pkl` do not exist. Because both M1 and M2 failed certification in Section 7, running `voynich` with the current M1/M2 rules would produce `"not decided (instrument)"`.

### 5.2 the project owner's reference plume (`1118_reference.py`, J1)

Executed on CPU in this worktree (using `tools/stroketrace/skeleton.thin` fallback because `cv2.ximgproc` and `skimage` are not installed; see Deviations). Outputs: `results111/reference/reference_plume.json`, `results111/reference/reference_trace.png`.

- **Input:** `results111/reference/sig_top2.png` (Symbol Lab symbol, source still being identified, the project owner's screen photo 2026-11-22, turned 180 deg with lower part removed).
- **Frame:** `T = 293.0`, `xh = 108.0`, `bar_x = [75, 562]`, `ordered_points = 729` (of `776` skeleton points).
- **Measurements:**
  - `position = "centre"` (`base_x = 0.5031`, `cent_x = 0.4763`), `attached = True`, `n_pieces = 1`, `closed = False`, `dot = False`.
  - `plume.cls = "two"`, `top_h = 2.6019 xh`, `size_len = 7.4848 xh`, `size_w = 2.4167 xh`, `after_top_len = 3.4326 xh`, `after_top_drop = 1.3611 xh`, `straight = 0.2089`, `curl_total = 29.3549 rad` (note: inflated by `step = 2.0 px` staircase turning over 729 points on a large `xh = 108 px` photo), `curl_end = 13.3515 rad`.

---

## 6. Behaviour (`C3`) and outputs (`C4`)

- **C3 (`results111/behaviour.json`):** **Not run.** Requires `results111/work/census_all.pkl`, `codes.json`, and recurring types from C2.
- **C4 (`1117_outputs.py`):** **Not run.** Contact sheets (`results111/sheets/`), dashboard `glyph_groups.json`, Explore task `explore_task_sort_marks.json`, and `data111/bench_mark_types.json` were not generated.

---

## 7. Controls (clustering & synthesis — FAILED / INCONCLUSIVE)

All control runs from `1114_synth.py`, `1112_ljs_marks.py`, and `1116_analysis.py controls` + `e1` are recorded in `results111/controls.json`, `scripts111/logs/synth.log`, and `scripts111/logs/analysis.log`.

### 7.1 Synthetic generation (`1114_synth.py`, `logs/synth.log`)

- `a2` (3-type: 100 bar, 100 plume, 100 loop): **282 / 300** detected (`bar: 97`, `plume: 95`, `loop: 90`).
- `b1` (1-type plume, 1.5x spread): **263 / 300** detected.
- `b1u` (1-type plume, 1.0x unscaled spread): **277 / 300** detected.

### 7.2 Real LJS 174 eye labels (`1112_ljs_marks.py`, `results111/controls/ljs_eye_labels.json`, `controls.json`)

- **Total candidates across LJS 174 f. 76r, 76v, 77r, 77v (`n = 212`):** `bar = 116`, `notmark = 32`, `hook = 19`, `hair = 13`, `loop = 13`, `unclear = 13`, `wavy = 6` (`ljs_eye_labels_pass1.json` covered the first 104 candidates; `ljs_eye_labels.json` covers all 212).
- **Forms with `>= 15` members:** only `bar` (`116`) and `hook` (`19`), giving `a1` `n = 135`.

### 7.3 Clustering control verdicts (`results111/controls.json`, `logs/analysis.log`)

| Control | Description | `n` | M1 `k` (`k_bic`) | M1 `dBIC` (null `p95`) | M2 `k` | ARI (`M1` / `M2`) | Gate criterion | Call |
|---|---|---:|---:|---:|---:|---|---|---|
| **a2** | Synth 3 types (bar/plume/loop) | 282 | 6 (6) | 4,794.1 (0.0) | 6 | 0.7797 / 0.3977 | `k1, k2 in {2,3,4}` & `ARI >= 0.5` | **FAIL** |
| **a2_n60** | Synth 3 types small-hand power | 60 | 4 (4) | 701.9 (0.0) | 1 | 0.8255 / — | (power diagnostic, not gated) | M1/M2 disagree |
| **b1** | Synth 1 type (plume, 1.5x spread) | 263 | 5 (5) | 3,338.8 (0.0) | 6 | — | `k1 = 1` and `k2 = 1` | **FAIL** |
| **b1u** | Synth 1 type (plume, 1.0x spread) | 277 | 5 (5) | 4,309.7 (0.0) | 6 | — | `k1 = 1` and `k2 = 1` | **FAIL** |
| **a1** | Real LJS (`bar` 116 vs `hook` 19) | 135 | 6 (6) | 678.5 (0.0) | 2 | 0.0659 / 0.0539 | `k1, k2 >= 2` & `ARI >= 0.30` | **FAIL** |
| **b2** | Real LJS single form (`bar` only) | 116 | 6 (6) | 658.3 (0.0) | 1 | — | `k1 = 1` and `k2 = 1` | **FAIL** (M1 fails; M2 = 1) |

- **Certification summary (`controls.json`):** `M1_certified = false`, `M2_certified = false`, `a1_pass = false`, `a2_pass = false`.
- **Diagnosis of failure:**
  1. **M1 Gaussian-null collapse:** Across every control (`a2`, `a2_n60`, `b1`, `b1u`, `a1`, `b2`), the 30 single-Gaussian null samples had `null_mean = 0.0`, `null_sd = 1e-9`, `p95 = 0.0`. Because `GaussianMixture(..., reg_covar=1e-4)` on 12 z-scored features at `n = 116–282` never produced a lower BIC for `k > 1` on a truly Gaussian sample, `dBIC` was always `0.0` under the null, while any mild non-Gaussianity in real or synthetic strokes (bounded `straight`, `base_x`, circular `cos2t`/`sin2t`, skewed lengths) caused M1 to pick `k = 5` or `6` with `z ~ 10^11–10^12`.
  2. **M2 PCA-box gap over-splitting:** Uniform sampling over the bounding box of PCA scores (`m2` in `lib111_cluster.py`) is far wider than the curved manifold occupied by 1-type plumes (`b1`, `b1u`), causing Gap(k) to keep increasing up to `k = 6` on unimodal synthetic plumes (`k2 = 6` on both `b1` and `b1u`). Only on LJS `bar` (`b2`, `n = 116`) did M2 stay at `k = 1`, and on `a1` (`k2 = 2`) its clusters did not match the eye forms (`ari_m2 = 0.0539`).

### 7.4 Post-hoc exploratory separation check E1 (`controls.json`, not preregistered)

After the preregistered controls failed, `1116_analysis.py e1` computed two 1-D projection statistics on the 2-means centroid axis (`lib111_cluster.separation`): bimodality coefficient (`BC`) and Ashman's `D`. **These were not preregistered and do not certify C2:**

| Set | Type structure | `n` | `bc` | `ashman_d` | `minor_share` |
|---|---|---:|---:|---:|---:|
| `a2` | Synth 3 types | 282 | 0.8379 | 8.2572 | 0.3227 |
| `a1` | Real LJS (`bar` vs `hook`) | 135 | 0.8298 | 2.9720 | 0.1852 |
| `a1_all_forms` | Real LJS (5 non-notmark/unclear forms) | 167 | 0.7879 | 3.3450 | 0.2156 |
| `b1` | Synth 1 type (1.5x spread) | 263 | 0.5788 | 2.5172 | 0.2433 |
| `b1u` | Synth 1 type (1.0x spread) | 277 | 0.7272 | 2.1679 | 0.0794 |
| `b2` | Real LJS 1 form (`bar` only) | 116 | 0.8160 | 2.3873 | 0.1466 |

Even post-hoc, `BC > 0.555` triggers on every single-type control (`b1`, `b1u`, `b2`), and `ashman_d` shows only a narrow gap between single-type controls (`2.17–2.52`) and real LJS multi-form sets (`2.97–3.35`).

---

## 8. Deviations

- **D1 (`lib111.py`, `census_summary.json`):** Local band top `T` computed from the median bottom of x-height glyph boxes (`XBAND`) on the same line within `±5 xh` (`T = median(bottom) - xh`, fallback `cy - xh/2` if `< 3` boxes) rather than line-level `cy - xh/2`.
- **D2 (`lib111.py`, `census_summary.json`):** `comp_top` exclusion lowered from `2.2 xh` to `1.5 xh`.
- **D3 & D4 (`1112_ljs_marks.py`):** LJS 174 f. 76v alone had too few non-bar marks; f. 77r (`0331_0164.tif`, two columns; D3) and then f. 76r (`0331_0162.tif`, excluding small-hand foot notes) and f. 77v (`0331_0165.tif`; D4) were added. Still only `bar` (`116`) and `hook` (`19`) reached `>= 15` members.
- **D5 (`lib111.py`, `1115_validation.py`, `1116_analysis.py`):** Round-112 hygiene filter (`data112/r22_crosswalk.json` + `glyph_instances.jsonl.gz`, dropping `IoU >= 0.3` matches carrying `INTRUSION`, `MERGED`, `FRAGMENT`, `DRAWING`, or `AMBIGUOUS`) added at coordinator request before C2/C3 (`voynich()`). Not yet executed on Voynich.
- **D6 (`lib111.py`, `1118_reference.py`):** `plume_shape()` thresholds fixed in `lib111.py` before Voynich counting, and the project owner's flipped reference shape (`sig_top2.png`, J1) added. In this worktree, `1118_reference.py` was updated with a fallback to `tools/stroketrace/skeleton.thin` because `cv2.ximgproc` and `skimage` are not installed in Python 3.14 here.
- **D7 (`lib111.py`):** The stroketrace book run switched from v2.3 to v2.3.1 at 08:49; remaining census pages were traced with frozen v2.3 (`code_v230`, `params_hash d9231624deddf535`) so all census pages share one tracer version.
- **E1 (`1116_analysis.py`, `controls.json`):** Post-hoc exploratory separation check (`bc`, `ashman_d`) added after preregistered controls failed; labelled exploratory only.

---

## 9. Limits

- **Clustering instrument failure:** Both M1 and M2 failed certification on synthetic and real controls; therefore Round 111 cannot decide between "one continuous sloppy mark" and "distinct mark types" with this instrument.
- **Unvalidated census:** `1115_validation.py` was never run (`results111/validation/` absent), so the `0.8191` (`sh`) vs `0.2737` (`ch`) mark rates lack human-consensus kappa and attachment-accuracy checks.
- **Partial `collect()` snapshot:** `results111/census_summary.json` covers `72` of the `88` aligned pages (`4,081` records); the remaining 16 pages completed in `census.log` by 11:57 but were not re-collected into `census_summary.json`, and `results111/work/` is absent here.
- **Hand & page coverage:** Only hands 1, 2, and 5 appear in the 72-page summary (hand 5 has only 14 `sh` and 41 `ch`; hands 3 and 4 are absent).
- **Reference trace scale:** `1118_reference.py`'s `curl_total = 29.35 rad` on `sig_top2.png` reflects pixel-staircase turning at `step = 2.0 px` on a high-resolution (`xh = 108 px`) photograph and should not be compared raw against Voynich stroketrace polylines without matched smoothing/resampling.
