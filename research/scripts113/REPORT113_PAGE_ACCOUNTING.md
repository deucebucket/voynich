> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 113 report: page accounting, drawn objects, unpainted layers (status at chain 1 & chain 2 completion)

Date: 2026-11-23  
Preregistration: `scripts113/PREREG113_PAGE_ACCOUNTING.md` (written 2026-11-22)  
Addenda: `scripts113/ADDENDUM113_WRITING_IN_DRAWINGS.md`, `scripts113/ADDENDUM113B_ROOTS_AS_SCRIPT.md` (with Amendment B-1), `scripts113/ADDENDUM113C_TWO_ARM_MOTIF.md`, `scripts113/ADDENDUM113D_HEADWEAR_AND_CAPS.md`

**Scope & ground rules.** Image geometry and colour only. No decipherment claims, no assigned meanings, and no identifications of plants or things. All numbers below come directly from verified JSON and log files on disk in this worktree (`results113/`, `data113/`, `scripts113/logs/`) and read-only intermediate stores (`var/r113/`).

---

## Executive summary and gate calls

Round 113's two long-running background pipelines (`run113_chain1.sh` and `run113_chain2.sh`) both reached `DONE` on 2026-11-22:
- **Segmentation & Pass-1 accounting (`chain1.log`):** **213 / 213** workshop images completed Pass-1 pixel accounting (`var/r113/acc1/`, `var/r113/maps1/`) and SAM ViT-B segmentation (`var/r113/seg/`, 4,760 candidate nodes from 6,449 raw masks).
- **Unpainted layers (`chain2.log`):** **213 / 213** workshop images generated full-size `inkonly.jpg`, `paintonly.jpg`, `hidden.png`, and per-colour paint layers (`var/r113/layers/`, `data113/unpaint/`), and completed synthetic/negative validation (`U1`, `U2`).
- **Downstream steps not yet run:** Full 213-page object classification (`1133_objects.py` currently only reflects an early 5-page dev run), Pass-2 page accounting (`1131_accounting.py --pass 2`), all blind by-eye validations (`A2`, `S1`, `U3`), and the full scoring/statistical phases of Addenda A–D remain **pending**.

| Gate / Control | Target (Prereg) | Observed on Disk | Call |
|---|---|---|---|
| **A1** (Page accounting overall / median) | Pixel-weighted overall `>= 98%` and median page `>= 98%` | Pass 1 only (pre-object polygons): overall **91.001%**, median **92.434%** (`0 / 213` pages `>= 98%`); Pass 2 not run | **NOT MET / NOT CERTIFIED** (Pass 2 & A2 pending) |
| **A2** (By-eye pixel sample, `n=400`) | Accuracy `>= 85%`, Cohen's kappa `>= 0.6` | Not run (`eye_a2_key.json` / `eye_a2_score.json` absent; requires Pass 2) | **PENDING** |
| **S1** (By-eye object sample, `n=150`) | `good >= 70%`, high-conf type acc `>= 75%`, kappa `>= 0.6` | Not run (requires full 213-page `objects.json`) | **PENDING** |
| **S2** (`data56` recall, `n=1,058`) | Recall `>= 70%` of 1,058 entries | **0 / 1,058 (0.0%)** on current partial `objects.json` (only 5 non-`data56` pages classified) | **NOT MET / PENDING** (full `1133_objects.py` run needed) |
| **U1** (Synthetic wash positive control, `n=240`) | Wash centreline `F >= 0.793` | `unpaint` wash `mean_f = 0.8678` (`0.868`, CI95 `[0.8497, 0.8862]`), `U1_pass: true`; **HOWEVER**, `no_unpaint` control wash `mean_f = 0.8817` (`0.882`, CI95 `[0.8637, 0.9001]`) | **THRESHOLD MET, CONTROL FAILED** (`unpaint` did **not** beat `no_unpaint`: `-0.0139` F) |
| **U2** (Unpainted negative control, `n=30`) | Unchanged `>= 99%` of page mask on all 30 clean pages | **`n_pass = 0 / 30`**, `mean_unchanged = 0.94966`, `min = 0.91963` (`f77r`), `max = 0.97945` (`f1r`) | **FAIL** (`U2_pass: false`) |
| **U3** (By-eye unpaint check, 20 pages x 3) | `yes/mostly >= 80%` on both, invented `<= 5%` | Not run (`eye_u3_key.json` / `eye_u3_score.json` absent) | **PENDING** |
| **Sec. 5** (Multispectral bands check) | Descriptive IR check on 10 MSI folios | 4 / 479 MSI files retrieved; Drive quota exceeded | **NOT RUN** |

---

## 1. Page accounting (`1131_accounting.py`, Pass 1 vs Pass 2)

### 1.1 Pass-1 results across all 213 images (`var/r113/acc1/`, `chain1.log`)
Pass 1 ran before object segmentation (`n_objects_used = 0` on every page), so `drawing_ink` only captured dark non-text components with skeleton length `> 3 * pitch` or within 3 px of a paint zone rim. During Pass 1 (`chain1.log`, 09:07:51–11:23:35), `var/r113/ALLOW_V1` was active because the v2 book run had restarted (`103` pages used `v2`, `101` pages fell back to `v1`, and `9` binding/cover images had `trace = None`). Note that the v2 book run later finished (`var/stroketrace_v2/stage/results96/stroketrace/run_summary.json`: `n_pages = 204`, `ok = 204`, `errors = {}`), so a Pass-2 run can use `v2` strokes on all 204 manuscript pages.

Totals at 0.5x frame over all **213** workshop images:
- **Page mask area (`page_mask_px`):** `577,010,109` px
- **Outside mask area (`outside_mask_px`):** `49,782,427` px
- **Marked pixels denominator (`marked_px`):** `86,068,824` px (`14.916%` of `page_mask_px`)
- **Overall % accounted (pixel-weighted, Pass 1):** **91.001%** (`7,745,291` unaccounted px)
- **Per-page % accounted (Pass 1):** median **92.434%**, min **56.532%** (`f103r`), max **97.948%** (`tail`); **0 / 213** pages reached `>= 98.0%`.

| Class (Pass 1, 213 images) | Pixels (0.5x) | Share of Marked Pixels |
|---|---:|---:|
| `paint:green` | 25,433,920 | 29.551% |
| `text` | 20,973,316 | 24.368% |
| `drawing_ink` | 10,082,406 | 11.714% |
| `paint:red_brown` | 9,145,852 | 10.626% |
| `unaccounted` | 7,745,291 | 8.999% |
| `paint:yellow_ochre` | 7,359,766 | 8.551% |
| `paint:blue` | 3,530,992 | 4.103% |
| `label_text` | 760,137 | 0.883% |
| `margin_addition` | 530,256 | 0.616% |
| `stain_damage` | 428,028 | 0.497% |
| `paint:other` | 78,860 | 0.092% |
| **Total marked** | **86,068,824** | **100.000%** |

Breakdown by coarse section (Pass 1):

| Section | Images | Marked Pixels (0.5x) | Overall % Accounted | Median Page % Accounted |
|---|---:|---:|---:|---:|
| `astro_zodiac` | 14 | 3,880,153 | 77.254% | 75.542% |
| `bath` | 20 | 7,502,974 | 90.126% | 92.414% |
| `binding` | 9 | 1,472,103 | 93.271% | 94.595% |
| `cosmo` | 2 | 730,438 | 88.300% | 85.762% |
| `herbal` | 128 | 53,253,225 | 92.877% | 92.921% |
| `pharma` | 12 | 8,723,969 | 89.942% | 89.930% |
| `rosettes` | 4 | 3,049,318 | 84.095% | 89.706% |
| `stars` | 24 | 7,456,644 | 89.518% | 91.036% |

The lowest-accounted Pass-1 pages (`f103r` at `56.532%`, `72v-part` at `66.069%`, `f73v` at `70.284%`, `71v-and-72r` at `71.635%`, `f73r` at `72.224%`, `f78v` at `72.971%`, `70v-part` at `73.211%`) are predominantly `astro_zodiac`, `stars`, and `bath` pages that used `v1` stroke fallback during Pass 1 and contain abundant short dark drawing components (hatching, stars, radial lines) not yet captured by Pass-2 object polygons.

### 1.2 Pass 2 and A2 certification status
- **Pass 2 (`data113/accounting/`, `var/r113/maps2/`):** **NOT RUN** (0 / 213 pages). Blocked until `1133_objects.py` generates a full 213-page `data113/objects.json`.
- **A2 (`results113/eye_a2_score.json`):** **NOT RUN**. A1 is therefore reported as **not met (Pass 1) and not certified**.

---

## 2. Drawn-object segmentation (`1132_segment.py`, `1133_objects.py`)

### 2.1 SAM ViT-B segmentation (`var/r113/seg/`, `chain1.log`)
- **Completion:** **213 / 213** images segmented (`chain1.log` finished 14:35:12 on 2026-11-22 with zero errors).
- **Candidate mask nodes:** **6,449** raw SAM masks (`n_raw`) deduplicated to **4,760** tree nodes across 213 pages (`mean = 22.35`, `median = 17.0`, `min = 0`, `max = 183` on `94v-and-95r`). Four images yielded 0 nodes (`f105r`, `f106r`, `f116r`, `spine`).

### 2.2 CLIP object catalogue and `data56` reconciliation (partial state)
- **`data113/objects.json` & `data113/reconcile_data56.json`:** Currently on disk from an early partial run covering only **5 pages** (`f2v`, `f3v`, `f4r`, `f4v`, `f5r`): **9** objects, **24** parts, **2** small objects (**35** entries total; `var/r113/crops/` and `var/r113/objmasks/` hold 38 files). Type counts in this 5-page file: `stem` (9), `leaf` (8), `tube_pool` (5), `other_part` (5), `plant` (4), `star` (2), `animal` (1), `other` (1).
- **`data56` reconciliation (S2):** **0 / 1,058** (`0.0%`) matched (`match` and `match_with_small`), because none of those 5 pages appear in `data56`'s 48 catalogued pages.
- **Pending:** Re-running `1133_objects.py` across all 213 segmented pages (4,760 nodes), computing full S2 recall, and running S1 (`1136_samples.py s1` + two blind passes + `1137_score_eye.py s1`).

---

## 3. Unpainted layers and validation (`1134_layers.py`, `1135_unpaint_validate.py`)

### 3.1 Full-size page layers (`var/r113/layers/`, `data113/unpaint/`, `chain2.log`)
- **Completion:** **213 / 213** pages processed (`chain2.log`: `unpaint pages done: 213` at 12:36:32).
- **Generated layers per page:** `inkonly.jpg` (213/213), `paintonly.jpg` (213/213), `hidden.png` (213/213), and per-colour layers where colour share `>= 0.2%`: `paint_red_brown.png` (202 pages), `paint_yellow_ochre.png` (199), `paint_green.png` (155), `paint_blue.png` (149), `paint_other.png` (0). `accounting.png` is `0 / 213` (awaits Pass-2 `maps2`).
- **Aggregate statistics (`data113/unpaint/*.json`, 213 pages):**
  - `paint_half_frac`: mean **0.0895**, median **0.0923**, min **0.0055** (`f106r`), max **0.2464** (`f55v`).
  - `hidden_frac_of_paint` (dense paint with `dL <= -35` or `C >= 30` not kept as ink): mean **0.0543**, median **0.0376**, max **0.3341** (`f68v`). Total `hidden_px` across 213 pages = `11,049,102` full-size px; total `kept_ink_px` = `43,210,298` full-size px.

### 3.2 Validation U1: synthetic wash positive control (`results113/unpaint_u1.json`)
`1135_unpaint_validate.py u1 --n 240` evaluated **240** 512x512 crops (8 crops/page from 30 clean pages with `data24` `paint_share_total < 0.01`; dev pages `f2r`, `f75r`, `f68r` excluded), with synthetic washes sampled from 16 painted pages across `green`, `blue`, `red_brown`, and `yellow_ochre` (opacity `0.25–0.85`). Mean hidden fraction inside the synthetic wash was `0.0021` (counted as misses).

| Method & Scope (`n=240`) | Mean Centreline F | 95% Bootstrap CI | Mean Precision | Mean Recall |
|---|---:|---|---:|---:|
| **`unpaint` (inside wash)** | **0.8678** | [0.8497, 0.8862] | 0.8501 | 0.9118 |
| **`no_unpaint` control (inside wash)** | **0.8817** | [0.8637, 0.9001] | 0.8558 | 0.9403 |
| **`round24` ink-only (inside wash)** | **0.8653** | [0.8454, 0.8845] | 0.8631 | 0.8848 |
| `unpaint` (whole crop) | 0.8608 | [0.8449, 0.8758] | 0.8728 | 0.8642 |
| `no_unpaint` control (whole crop) | 0.8634 | [0.8475, 0.8788] | 0.8937 | 0.8579 |
| `round24` ink-only (whole crop) | 0.8631 | [0.8453, 0.8800] | 0.8743 | 0.8606 |

**Critical negative finding on U1:** Although `unpaint` wash F (`0.8678`) exceeds the prereg threshold (`>= 0.793`, yielding `U1_pass: true` in `unpaint_u1.json`), **unpaint did NOT beat the `no_unpaint` control (`0.8678` vs `0.8817`, mean delta `-0.0139`, median delta `-0.0044`; `unpaint` beat `no_unpaint` on only `67 / 240` crops, tied on `23`, and lost on `150`)**. On whole crops as well, `unpaint` (`0.8608`) trailed both `no_unpaint` (`0.8634`) and `round24` (`0.8631`). Because `no_unpaint` applies `lib113`'s dark-ink rule (including the D2 black top-hat) directly to the translucent multiplicative wash, it retains higher recall (`0.9403` vs `0.9118`), whereas `unpaint` drops ink at higher opacity and on `red_brown` washes:

Breakdown inside wash by opacity bin and paint colour group (`results113/unpaint_u1.json`):

| Stratum | `n` | `unpaint` Wash F [CI95] | `no_unpaint` Wash F [CI95] | `round24` Wash F [CI95] |
|---|---:|---:|---:|---:|
| Opacity `0.25–0.45` | 94 | 0.9166 [0.8948, 0.9349] | **0.9258** [0.9048, 0.9429] | 0.9198 [0.8995, 0.9370] |
| Opacity `0.45–0.65` | 67 | **0.8657** [0.8361, 0.8944] | 0.8603 [0.8193, 0.8978] | 0.8429 [0.8042, 0.8803] |
| Opacity `0.65–0.86` | 79 | 0.8117 [0.7728, 0.8487] | **0.8475** [0.8120, 0.8810] | 0.8193 [0.7781, 0.8572] |
| Colour `green` | 71 | **0.8660** [0.8363, 0.8920] | 0.8633 [0.8253, 0.8953] | 0.8252 [0.7834, 0.8624] |
| Colour `blue` | 48 | 0.8669 [0.8292, 0.9022] | **0.8675** [0.8217, 0.9081] | 0.8316 [0.7784, 0.8800] |
| Colour `red_brown` | 55 | 0.8193 [0.7651, 0.8669] | 0.8545 [0.8090, 0.8935] | **0.8748** [0.8396, 0.9046] |
| Colour `yellow_ochre` | 66 | 0.9109 [0.8841, 0.9335] | **0.9347** [0.9121, 0.9537] | 0.9250 [0.8995, 0.9456] |

### 3.3 Validation U2: negative control on unpainted pages (`results113/unpaint_u2.json`)
- **Result: FAIL (`U2_pass: false`).**
- **Sample:** **30** clean pages (`data24` `paint_share_total < 0.01`, dev pages excluded).
- **Target:** `inkonly` unchanged (within `±2` RGB per channel inside page mask) in `>= 0.99` of page-mask pixels on every page.
- **Observed:** **`n_pass = 0 / 30`**, **`mean_unchanged = 0.94966`** (median `0.95254`), **`min_unchanged = 0.91963`** (`f77r`, `paint_share_data24 = 0.00984`), max `0.97945` (`f1r`, `paint_share_data24 = 0.00223`).
- **Cause:** Even on pages with `< 1%` `data24` paint share, `unpaint113.py` includes pixels with `v2` `paint_posterior >= 0.5`, closes and dilates the full-size paint region (`7x7` close + `7x7` dilate), applies a Gaussian feather (`sigma = 1.5`, floor `0.85`), and replaces pixels inside the expanded region with `vellum_field + mirror_tiled_texture_residual`, altering 2.05%–8.04% of page-mask pixels by `> 2` RGB units.

### 3.4 Validation U3 and Multispectral check
- **U3 (by-eye check, 20 painted pages x 3 crops):** **PENDING** (not yet sampled or scored).
- **Multispectral bands (Section 5):** **NOT RUN**. Only 4 of 479 MSI files are retrieved; a retry of an infrared band returned Drive's "Quota exceeded" page.

---

## 4. Exploratory Addenda A–D: verbatim hypotheses, computed artifacts, and pending work

### Pre-1500 herbal null corpus (shared by Addenda A, B, C)
- **Status: READY.** `ledger/sources/herbals113/manifest.json` records 18 openly licensed pages (6 each from Wellcome `MS.573` mid-13th c., `MS.574` early 15th c., and `MS.336` late 15th c., Public Domain Mark 1.0) plus 1 extra `MS.574` page (`c054`, without text box). `data113/herbal_boxes.json` records by-eye coordinates set on 2026-11-22 before any detector or scoring ran (`17` pages with `text_box`, `21` `drawing_boxes`, `20` `roots`, `20` `tops`).

### Addendum A: glyph-like marks inside drawn objects (`ADDENDUM113_WRITING_IN_DRAWINGS.md`, `1139_writing_in_drawings.py`)
- **The project owner (verbatim):** [project hypothesis, see Research Questions in the ledger]
- **History status:** W. R. Newbold (1921) and J. M. Manly (1931, *Speculum* 6) are cited in `ADDENDUM113_WRITING_IN_DRAWINGS.md` and `1143_push_workshop.py`; both are marked *reported* (primary texts were not read in this worktree).
- **Computed so far:** None (`data113/writing_in_drawings.json`, `results113/writing_in_drawings.json`, `var/r113/writing113/{nulla,nullb,positive}.json` do not exist).
- **Pending:** `detect`, `nullb`, `positive`, `herbals`, `summary`, and the by-eye precision sample (`>= 80` flagged spots, two blind passes). Blocked on full 213-page `data113/objects.json` and Pass-2 `data113/accounting/` + `var/r113/maps2/`.

### Addendum B + Amendment B-1: drawn roots as script (`ADDENDUM113B_ROOTS_AS_SCRIPT.md`, `1140_roots_as_script.py`)
- **The project owner (verbatim):** [project hypothesis, see Research Questions in the ledger]
- **Amendment B-1 (dated 2026-11-22, before any comparison):** Named case `f2r` (`0005-f2r.jpg`) red bottom root: whole box `x 1130–1950, y 3220–3640`; centre-only box `x 1380–1780, y 3300–3630`.
- **Computed so far (`var/r113/roots113/refs.json`, `refs.npz`, `positives_src.npz`):**
  - `1140_roots_as_script.py refs` completed: **1,000** most frequent ZL EVA word types rendered with font v3 (`n_words = 1000`), **400** 6-pitch real-ink text line segments from 40 `v2` pages (`n_ink = 400`), and **40** positive-control source segments from 40 disjoint `v2` pages (`n_pos = 40`).
- **Pending:** `score` (`var/r113/roots113/scores.jsonl`), `stats` (`results113/roots_as_script.json`: Mann-Whitney U vs nulls N1 and N2, positive control `P` check, named `f2r` scores).

### Addendum C: two-armed curl on a base motif (`ADDENDUM113C_TWO_ARM_MOTIF.md`, `1141_two_arm_motif.py`)
- **The project owner (verbatim):** [project hypothesis, see Research Questions in the ledger]
- **Computed so far (`var/r113/motif113/calibration.json`, `sprig_match.json`):**
  - **Template calibration (`calibration.json`):** **192** synthetic templates. On 500 jittered synthetic motifs, 90th-percentile hit threshold **`T = 2.4635`** (`positive_recall_at_T = 0.9`, `pos_median = 1.6555`). On 500 synthetic non-motif shapes (1, 3, or 4 random smooth curves), **`false_alarm_at_T = 0.41`** (**41%** false-alarm rate; `neg_median = 2.6783`).
  - **The project owner's sprig location (`sprig_match.json`):** Normalised cross-correlation of negated `images/31.webp` against all 213 pages at 0.25x placed top match on **`f1r`** (`ncc = 0.6113`, scale `0.7`, `box_full = [388, 896, 784, 1528]`); runner-up `f15r` (`ncc = 0.4413`, scale `0.35`, `box_full = [2160, 1736, 2360, 2052]`). By-eye verification of the `f1r` match is pending.
- **Pending:** `census` (`var/r113/motif113/census.jsonl` across sources V, R, G, D, H, named examples) and `stats` (`results113/two_arm_motif.json`: hit rates, Fisher's exact test, Poisson rate ratio vs herbal null H).

### Addendum D: zodiac headwear census and `f4r` bud caps (`ADDENDUM113D_HEADWEAR_AND_CAPS.md`, `1142_headwear.py`)
- **The project owner (verbatim):** [project hypothesis, see Research Questions in the ledger]
- **Computed so far (`data113/zodiac_medallions.json` + prereg/script boxes):**
  - Zodiac medallion centres and later-hand month labels (`data24/later_writings.json`) recorded for all **8** zodiac images (**12** diagrams: `f70v2` mars, `f70v1` aberil, `f71r` aberil, `f71v` may, `f72r1` may, `f72r2` jong, `f72r3` iollet, `f72v3` augst, `f72v2` septe(m)b(r), `f72v1` octe(m)bre, `f73r` nove(m)bre, `f73v` decebre).
  - **10** `f4r` bud-cap boxes set by eye in prereg/`1142_headwear.py` (5 top-cluster caps + single buds B1–B5).
- **Pending:** `candidates` (`results113/eye_d1_key.json`, blocked on Pass-2 `data113/accounting/` and full `data113/objects.json`), two blind passes + third-pass adjudication + completeness check (`census` -> `results113/headwear_census.json`), and `shapes` (`results113/crowns_shapes.json`).

---

## 5. Deviations (dated 2026-11-22 / 2026-11-23)

All code deviations from `scripts113/PREREG113_PAGE_ACCOUNTING.md` implemented in `scripts113/` and observed execution state on disk:
1. **D1 (`1131_accounting.py`, 2026-11-22):** Margin text-like clusters (`margin_zone`) are assigned `margin_addition` *before* the general `label_text` rule rather than after, so margin clusters are not swallowed by `label_text`.
2. **D2 (`lib113.py`, `1131_accounting.py`, 2026-11-22):** Faint dark marks also count as `dark` ink when a 9-px disc black top-hat on `L` exceeds `10.0` (`TOPHAT_L`) and `dL < -10.0` (`FAINT_DL`), and count as ink when `(cls24 == INK) | (C < ink_chroma_max)` and `paint_posterior < 0.5`.
3. **D3 (`1132_segment.py`, 2026-11-22):** SAM prompting used two scales: a whole-page 1024-px view (up to 96 farthest-point prompts) plus 1024-px tiles (with `CELL = 64` px at 0.5x rather than 32 px, capped at 64 prompts/tile) run only on `bath`, `astro_zodiac`, `rosettes`, `cosmo`, `pharma`, or wide composite images (`W > 1.3 * H`).
4. **D4 (`1133_objects.py`, 2026-11-22):** Used `laion/CLIP-ViT-B-32-laion2B-s34B-b79K` (MIT, safetensors) instead of `openai/clip-vit-base-patch32`, because the OpenAI repository lacked a safetensors weight file.
5. **D5 (`unpaint113.py`, 2026-11-22):** Inside the paint region, ink preservation added the `v2` U-Net ink probability head (hysteresis seed `0.7` / grow `0.4`) alongside `darker` and `ink_up`.
6. **Execution state at closeout (2026-11-23):**
   - `var/r113/ALLOW_V1` was set at 2026-11-22 10:07 while the `v2` book run was restarting (`103` pages `v2`, `101` pages `v1`, `9` binding `None` in Pass 1).
   - `data113/objects.json` and `data113/reconcile_data56.json` currently contain only an early 5-page dev slice (`f2v`, `f3v`, `f4r`, `f4v`, `f5r`), not the 213-page SAM output; Pass 2 accounting, blind by-eye validations (`A2`, `S1`, `U3`), Symbol Lab (`1138_symbollab.py`), workshop push (`1143_push_workshop.py`), and Addenda A–D final scoring remain unexecuted.
