> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 108 Report: OCR v2 (`scripts108/REPORT108_OCR_V2.md`)

**Related issue:** #153  
**Preregistration:** [PREREG108_OCR_V2.md](PREREG108_OCR_V2.md) (written 2026-11-22)  
**Scope:** Glyph-shape line reading only. Zero decipherment claims and zero assigned meanings.

## The project owner's question (verbatim)

> [project hypothesis, see Research Questions in the ledger]

---

## Verdict up front

1. **Training is complete for all 12 planned runs** (`syn_big`, `syn_v1`, `full`, `noline`, `nodata`, `noaug`, `nosyn`, `nomodel`, `null0`, `null1`, `null2`, `ctl`; all `rc=0` in `results108/train_*.json`, with model checkpoints stored externally in untracked `var/round108/models/`).
   - `full` reached **0.1054** CER on the 93-line validation set (best epoch 11/12).
   - `nomodel` (`FULL - MODEL`: v1 CRNN architecture, unnormalized unsmoothed CTC, full training-pool vocabulary, `syn_v1` pretraining, `v2` ink-derived crops, full training pool, `v2` augmentation) reached the lowest validation CER at **0.0991** (mapped training vocab; **0.1002** when scored unmapped against full `zl` in `results108/score_nomodel.json`).
   - `nosyn` (no synthetic pretraining) failed to converge within the 12-epoch budget (**0.9137** val CER, stopped at epoch 7), showing synthetic pretraining is required under the CPU update budget.
2. **Held-out test reading improves substantially over Round 46 (`v1pub`) for the scored v2 variant (`nomodel`):**
   - On the frozen 18-page / 257-line Round 46 test set (`results108/score_nomodel.json`), **`nomodel` achieves 0.1094 (`0.109`) CER `zl_sp`** (`[0.080, 0.155]`, 1,207 / 11,037 edits) and **0.1051 (`0.105`) glyph-only CER `zl_glyph`** (`[0.073, 0.149]`, 965 / 9,181 edits), with word accuracy **0.683**.
   - Compared against Round 46's published v1 (`v1pub`: **0.183** `[0.132, 0.256]` `zl_sp`, **0.183** `zl_glyph`, **0.572** word accuracy), `nomodel` improves by paired difference **+0.073 `[+0.008, +0.147]`** (`zl_sp`) and **+0.078 `[+0.012, +0.155]`** (`zl_glyph`), with both 95% CIs strictly above 0.
   - Moving v1 onto the corrected line-map rows without retraining (`v1map`) already captures roughly two-thirds of the headline gap (**0.136** `[0.102, 0.176]` `zl_sp`, paired diff vs `v1pub` `+0.047 [-0.016, +0.120]`), primarily by fixing the two shifted pages (`f35r`, `f57r`); `v1map_v2` scores **0.135** (`[0.099, 0.176]`), and `v1map@lm` scores **0.132** (`[0.099, 0.172]`). Retraining with the v2 pipeline (`nomodel`) adds a further ~0.026–0.027 CER reduction over `v1map` / `v1map_v2` (and reduces CER even outside `f35r`/`f57r`: **0.103** vs `v1pub` **0.142** and `v1map` **0.129**).
3. **Is it done? Not completely — downstream evaluation is partially finished:**
   - Only `nomodel` and the `v1*` baselines (`v1pub`, `v1map`, `v1map_v2`, `v1map@lm`) have held-out test scores (`results108/score_*.json`).
   - Test-set scoring (`1083_read.py` / `1084_score.py`) has **not** yet been run for `full`, `noline`, `nodata`, `noaug`, `nosyn`, `null0..2`, `syn_big`, or `ctl` (`results108/control108.json`), nor have `1085_heads.py`, `1086_lm.py` on `nomodel`/`full`, or `1087_rare_glyphs.py` (`O6`) been run.
   - Existing `results108/book_reading108.json` and `results108/disagreements108.json` were produced with **`v1map_v2`** (the Round 46 v1 model on v2 crops), not `nomodel` or `full`.
   - Under prereg rule **O1**, because `control108.json` (C1 on the 209 held-out Lima test lines) is not yet generated (though `train_ctl.json` reached `0.0599` val CER `<= 0.15`), formal C1/N1 test-set gate sign-off remains **PENDING**; `N2` **PASSES** for `nomodel` (`z = -132.51`).

---

## 1. Data & Line-Crop Summary (`results108/lines108.json`, `wordbank108.json`)

From `results108/lines108.json` (built from `data108/line_zl_map.v1.json`, copy of `data96v2/line_zl/line_zl_map.v1.json` @ `390ac553`, `errors: []`):

- **Mapped pages:** 171 total (`144` train pages, `9` val pages, `18` test pages).
- **Total rows in `lines108.json`:** `5,745` (`3,460` from map `src="map"`, `2,282` unmapped rows `src="row"`, `3` Round-17 fallback test lines `src="r17"`: `f112v.22`, `f35r.2`, `f79r.4`).
- **Status breakdown:** `ok` 3,142, `unmapped` 2,282, `weak` 318, `r17` 3.
- **Split breakdown:**
  - `train`: `2,754` lines (by ZL hand: hand 1 `928`, hand 3 `907`, hand 2 `790`, hand 5 `81`, hand `?` `44`, hand 4 `4`).
  - `val`: `93` lines across 9 pages (hand 1 `78`, hand 2 `15`).
  - `test`: `257` lines across 18 pages (hand 1 `123`, hand 2 `78`, hand 3 `45`, hand 5 `11`).
  - Non-target rows kept for full-book reading: `other` `2,192`, `test_other` `281`, `val_other` `168`.
- **Lines with `no_text=True`:** `24` (`22` in `other`, `1` in `test_other`, `1` in `val_other`; `0` in `train`/`val`/`test`).
- **Real-crop wordbank (`results108/wordbank108.json`):** `481` segmented lines out of `2,754` training lines, yielding `3,755` word crops (by hand: hand 3 `1,445`, hand 1 `1,098`, hand 2 `1,063`, hand `?` `80`, hand 5 `60`, hand 4 `9`).

---

## 2. Training Runs, Ablations, and Nulls (`results108/train_*.json`)

All 12 training runs executed CPU-only (`CUDA_VISIBLE_DEVICES=""`) under Deviation 1 (`N_SYN = 20,000`, `1,000` updates per epoch, max `12` epochs for real runs / `8` for nulls, min `6`, lag `4`). All runs terminated cleanly (`rc=0`).

| Run | Kind / Config | Arch | Crop | Pool | Aug | Init | Smooth / Norm | Vocab (`\|V\|`) | Train / Val Lines | Best Val CER | Best Epoch | Epochs Run | Final Loss | CPU Hours |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `syn_big` | synthetic pretrain | `big` | `v2` | `all` | `v2` | `None` | `0.1` / `True` | `v2` (`33`) | `20,000` steps / `93` | `0.8806` (at step 20k) | — | 20k steps | `1.3943` | `3.49` |
| `syn_v1` | synthetic pretrain | `v1` | `v2` | `all` | `v2` | `None` | `0.0` / `False` | `all` (`87`) | `20,000` steps / `93` | `0.8687` (at step 7k; `0.9474` at 20k) | — | 20k steps | `0.5939` | `2.24` |
| `full` | FULL pipeline | `big` | `v2` | `all` | `v2` | `syn_big` | `0.1` / `True` | `v2` (`33`) | `2,754` / `93` | **`0.1054`** | `11` | `12` | `1.1172` | `2.90` |
| `noline` | FULL - LINE | `big` | `r46` | `all` | `v2` | `syn_big` | `0.1` / `True` | `v2` (`33`) | `2,754` / `93` | `0.1006` | `11` | `12` | `1.1110` | `1.71` |
| `nodata` | FULL - DATA | `big` | `v2` | `r46pages` | `v2` | `syn_big` | `0.1` / `True` | `v2` (`33`) | `800` / `93` | `0.1031` | `9` | `12` | `0.9894` | `1.43` |
| `noaug` | FULL - AUG | `big` | `v2` | `all` | `light` | `syn_big` | `0.1` / `True` | `v2` (`33`) | `2,754` / `93` | `0.1002` | `10` | `12` | `1.0799` | `1.26` |
| `nosyn` | FULL - SYN | `big` | `v2` | `all` | `v2` | `None` | `0.1` / `True` | `v2` (`33`) | `2,754` / `93` | `0.9137` | `2` | `7` | `3.1553` | `1.19` |
| `nomodel` | FULL - MODEL | `v1` | `v2` | `all` | `v2` | `syn_v1` | `0.0` / `False` | `all` (`87`) | `2,754` / `93` | **`0.0991`** (`0.1002` unmapped) | `11` | `12` | `0.2903` | `2.06` |
| `null0` | N1 shuffled seed 0 | `big` | `v2` | `all` | `v2` | `syn_big` | `0.1` / `True` | `v2` (`33`) | `2,754` / `93` | `0.7524` | `4` | `8` | `2.9006` | `0.59` |
| `null1` | N1 shuffled seed 1 | `big` | `v2` | `all` | `v2` | `syn_big` | `0.1` / `True` | `v2` (`33`) | `2,754` / `93` | `0.7664` | `6` | `8` | `2.9050` | `0.77` |
| `null2` | N1 shuffled seed 2 | `big` | `v2` | `all` | `v2` | `syn_big` | `0.1` / `True` | `v2` (`33`) | `2,754` / `93` | `0.7541` | `3` | `8` | `2.8770` | `0.59` |
| `ctl` | C1 Lima prints | `big` | `None` | `None` | `v2` | `None` | `0.1` / `True` | `all` (`79`) | `873` / `164` | `0.0599` | `11` | `12` | `1.1123` | `1.54` |

**Observations from validation curves:**
- Among the 5 converged Voynich variants (`full`, `noline`, `nodata`, `noaug`, `nomodel`), validation CER spans `0.0991–0.1054` (a `0.0063` spread, below the preregistered `~0.01` interpretation threshold, on `93` validation lines). Notice that `nomodel` (`v1` arch, unsmoothed/unnormalized CTC, `87`-token vocab) actually beat `full` (`big` arch, smoothed CTC, `33`-token vocab) on validation (`0.0991` vs `0.1054`) and reached lower loss (`0.2903` vs `1.1172`) at epoch 11, suggesting the `big` + `smooth=0.1` model may be slightly under-converged at `12` epochs of `1,000` updates or over-regularized by `smooth=0.1` + `aug_v2` relative to `v1`.
- Note on `nomodel` validation CER (`0.0991` in `train_nomodel.json` vs `0.1002` in `score_nomodel.json`): `1082_train.py` uses `C.map_label(r["zl"], alphabet)`, which drops 5 rare `@`-codes (`@241;`, `@242;`, `@159;`, `@161;`, `@165;`) absent from the training alphabet (`3,078` mapped val units, `305` edits -> `0.09909`), whereas `1084_score.py` scores against the raw unmapped `zl` string (`3,083` units, `309` edits -> `0.10023`).
- `nosyn` failed to learn (`0.9137` val CER, early-stopped at epoch 7) without synthetic pretraining under the 12-epoch CPU schedule.
- All three N1 shuffled-label nulls (`null0..2`) stayed at `0.7524–0.7664` val CER.

---

## 3. Held-Out Test Set Scores (`results108/score_*.json`, `tables108.md`)

Frozen test set: Round 46's 18 pages, 257 lines (`11,037` `zl_sp` units, `9,181` `zl_glyph` units, `9,187` `rf` glyph units, `10,991` `rf_fold_sp` units). Paired diffs are `CER(v1pub) - CER(reader)` across 2,000 page-block bootstrap resamples.

| Reader | Val CER | Test `zl_sp` [95% CI] | Edits / Ref | Paired Diff vs `v1pub` [95% CI] | `zl_glyph` | `rf_raw_glyph` | `rf_fold_glyph` | `rf_fold_sp` | Without `f35r`/`f57r` (`zl_sp`) | Word Acc (ZL) |
|---|---|---|---|---|---|---|---|---|---|---|
| `v1pub` (round 46) | — | **0.1826** `[0.1324, 0.2560]` | `2015 / 11037` | `+0.0000` `[0.0000, 0.0000]` | `0.1833` | `0.2014` | `0.1886` | `0.1859` | `0.1416` `[0.1161, 0.1574]` | `0.5722` |
| `v1map` (v1, map rows, r46 crop) | `0.1064` | **0.1358** `[0.1023, 0.1756]` | `1499 / 11037` | `+0.0468` `[-0.0164, +0.1199]` | `0.1342` | `0.1534` | `0.1387` | `0.1377` | `0.1291` `[0.0898, 0.1689]` | `0.6327` |
| `v1map_v2` (v1, map rows, v2 crop) | `0.1009` | **0.1353** `[0.0993, 0.1756]` | `1493 / 11037` | `+0.0473` `[-0.0182, +0.1260]` | `0.1343` | `0.1537` | `0.1390` | `0.1375` | `0.1299` `[0.0882, 0.1694]` | `0.6223` |
| `v1map@lm` (`v1map` + 6-gram LM) | `0.1018` | **0.1321** `[0.0986, 0.1721]` | `1458 / 11037` | `+0.0505` `[-0.0120, +0.1234]` | `0.1296` | `0.1488` | `0.1341` | `0.1345` | `0.1256` `[0.0865, 0.1651]` | `0.6446` |
| `nomodel` (`FULL - MODEL`, best val) | `0.0991` / `0.1002` | **0.1094** `[0.0801, 0.1546]` | `1207 / 11037` | **`+0.0732`** `[+0.0075, +0.1469]` | **`0.1051`** | `0.1250` | `0.1102` | `0.1100` | **`0.1028`** `[0.0696, 0.1438]` | **`0.6834`** |

*Pending test scores (not yet generated in `results108/`):* `full`, `noline`, `nodata`, `noaug`, `nosyn`, `null0`, `null1`, `null2`, `syn_big`, `ctl` (`control108.json`), `+heads`, and `nomodel@lm` / `full@lm`.

### Per-stratum CER vs ZL (`zl_sp`, 18 test pages)

| Stratum | Lines | Pages | `v1pub` | `v1map` | `v1map@lm` | `v1map_v2` | `nomodel` |
|---|---|---|---|---|---|---|---|
| `h1\|herbal` | `123` | `12` | `0.1561` | `0.1433` | `0.1395` | `0.1462` | **`0.1342`** |
| `h2\|biological` | `43` | `1` | `0.1590` | `0.0997` | `0.0976` | `0.1079` | **`0.0864`** |
| `h2\|herbal` | `35` | `3` | `0.1525` | `0.1048` | `0.1037` | `0.0807` | **`0.0611`** |
| `h3\|stars` | `45` | `1` | `0.1613` | `0.1618` | `0.1562` | `0.1733` | **`0.1122`** |
| `h5\|herbal` | `11` | `1` | `0.7301` | `0.2004` | `0.1902` | `0.1616` | **`0.1370`** |

Notice that `h5|herbal` (which was severely affected by shifted lines in Round 46: `0.7301` -> `0.2004` on `v1map`) drops further to `0.1370` under `nomodel`, and `h2|herbal` reaches `0.0611`.

---

## 4. Controls & Gates (O1, N1, N2, Y)

| Gate / Control | Prereg Criterion | Observed Result | Status |
|---|---|---|---|
| **C1 Positive Control** (Lima prints, `1083b_control.py`) | Held-out test CER (209 lines, 19 columns) `<= 0.15` | `control108.json` **not yet generated**. Training run `train_ctl.json` reached **`0.0599`** val CER (164 lines, epoch 11/12; Round 46 test reference was `0.057`). | **PENDING** (test script not run) |
| **N1 Training Null** (3 shuffled-label seeds) | Each null test CER vs ZL `>= 0.60` and `>= 2x` best v2 | `score_null0..2.json` **not yet generated**. Validation CERs (`train_null0..2.json`): `null0 = 0.7524`, `null1 = 0.7664`, `null2 = 0.7541` (all `>= 0.60` and `> 7x` `full`/`nomodel` val CER). | **PENDING on test** (consistent on validation) |
| **N2 Evaluation Null** (30 cross-page label permutations) | Real test CER below every seed, `z <= -5` | **`nomodel`**: real `0.1094` vs null mean `0.8370` (sd `0.0055`, min `0.8292`), **`z = -132.51`**, ratio `0.1307`, `below_all = True`. (`v1pub`: `z = -103.51`; `v1map`: `z = -129.61`; `v1map@lm`: `z = -134.65`; `v1map_v2`: `z = -124.43`). | **PASS** (`nomodel` & all scored readers) |
| **O2 Primary Comparison** | Paired 95% CI of `CER(v1pub) - CER(v2 best greedy)` > 0 | `nomodel` vs `v1pub` (`zl_sp`): **`+0.0732 [+0.0075, +0.1469]`** (`zl_glyph`: `+0.0782 [+0.0117, +0.1548]`). | **PASS for `nomodel`** (`full` test pending) |
| **O3 Ablations** | Paired test CI vs `FULL` > 0 | `full`, `noline`, `nodata`, `noaug`, `nosyn` lack `score_*.json`; only val CERs available (`0.0991–0.1054`, `nosyn 0.9137`). | **PENDING** (test scoring incomplete) |
| **Y Yardstick** (RF1b vs ZL, Round 46) | Descriptive human-transcriber discrepancy reference | `0.023` folded, `0.017` glyph-only (Round 46); `nomodel` vs `rf_fold_glyph` is `0.1102`. | Reference only |

---

## 5. Language Model Effect (`results108/lm_v1map.json`, `score_v1map@lm.json`)

The 6-gram Witten-Bell character LM (`1086_lm.py`, prefix beam search width `16`) was trained on `2,352` ZL3b lines (`101,094` units) across `91` pages in the FIT quires (`D, E, G, N, O, S, T`) with test and validation pages excluded.

- **Hyperparameter selection on validation (`93` lines, `v1map`):**
  - Greedy val CER: `0.10639`
  - Grid over `lam in {0.1, 0.2, 0.3, 0.5}` x `beta in {0.0, 0.5, 1.0, 2.0}`: val CER ranged from `0.10185` (`lam=0.1, beta=0.5`, mapped `0.10140`) to `0.11742` (`lam=0.5, beta=0.0`).
  - Picked: **`lam = 0.1, beta = 0.5`** (`val_cer = 0.10185`).
- **Test effect on `v1map`:**
  - `zl_sp`: `0.1358` -> `0.1321` (`-0.0037` CER; paired diff vs `v1pub` `+0.0505 [-0.0120, +0.1234]`).
  - `zl_glyph`: `0.1342` -> `0.1296` (`-0.0046` CER).
  - `rf_fold_glyph`: `0.1387` -> `0.1341` (`-0.0046` CER).
  - Word accuracy: `0.6327` -> `0.6446` (`+0.0119`).
- **Caveat:** LM decoding was **not** run on `nomodel` or `full`. As noted in the preregistration and `lm_v1map.json`, a ZL-trained LM pulls readings toward ZL's spelling and word-break conventions; greedy decoding remains primary.

---

## 6. Per-Unit Recall, Top Confusions, and Remaining Errors (O5, O7)

### Per-unit recall vs ZL on the 257 test lines (`score_v1pub.json`, `score_v1map.json`, `score_nomodel.json`)

Per `PREREG108_OCR_V2.md`, classes with `< 20` test occurrences are listed below without interpretation.

| Unit | Test `n` | `v1pub` recall | `v1map` recall | `nomodel` recall | `nomodel` sub / del | Note |
|---|---|---|---|---|---|---|
| `<sp>` | `1856` | `0.873` | `0.902` | `0.888` | `19 / 188` | |
| `o` | `1327` | `0.866` | `0.915` | `0.927` | `36 / 61` | |
| `e` | `1000` | `0.843` | `0.865` | `0.896` | `23 / 81` | |
| `y` | `988` | `0.840` | `0.860` | `0.923` | `22 / 54` | |
| `a` | `711` | `0.835` | `0.910` | `0.914` | `27 / 34` | |
| `i` | `700` | `0.869` | `0.907` | `0.926` | `9 / 43` | |
| `d` | `694` | `0.847` | `0.906` | `0.932` | `15 / 32` | |
| `ch` | `687` | `0.840` | `0.868` | `0.891` | `22 / 53` | |
| `k` | `499` | `0.888` | `0.928` | `0.940` | `4 / 26` | |
| `l` | `498` | `0.821` | `0.912` | `0.936` | `10 / 22` | |
| `n` | `378` | `0.878` | `0.915` | `0.942` | `8 / 14` | |
| `r` | `339` | `0.823` | `0.855` | `0.879` | `22 / 19` | |
| `t` | `325` | `0.837` | `0.889` | `0.905` | `14 / 17` | |
| `sh` | `294` | `0.813` | `0.864` | `0.901` | `14 / 15` | |
| `q` | `290` | `0.876` | `0.914` | `0.917` | `9 / 15` | |
| `s` | `126` | `0.603` | `0.698` | `0.746` | `16 / 16` | rare (`n >= 20`) |
| `p` | `79` | `0.658` | `0.684` | `0.848` | `1 / 11` | |
| `cth` | `68` | `0.721` | `0.779` | `0.794` | `9 / 5` | |
| `ckh` | `55` | `0.745` | `0.909` | `0.945` | `0 / 3` | |
| `m` | `46` | `0.543` | `0.609` | `0.804` | `5 / 4` | rare (`n >= 20`) |
| `f` | `22` | `0.545` | `0.682` | `0.455` | `7 / 5` | rare (`n >= 20`) |
| `h` | `15` | `0.133` | `0.533` | `0.467` | `6 / 2` | `n < 20` (listed only) |
| `cph` | `12` | `0.667` | `0.583` | `0.667` | `3 / 1` | `n < 20` (listed only) |
| `g` | `10` | `0.000` | `0.200` | `0.300` | `6 / 1` | `n < 20` (listed only) |
| `cfh` | `7` | `0.429` | `0.429` | `0.571` | `3 / 0` | `n < 20` (listed only) |
| `c` | `4` | `0.250` | `0.000` | `0.000` | `3 / 1` | `n < 20` (listed only) |
| `b` | `3` | `0.000` | `0.000` | `0.000` | `3 / 0` | `n < 20` (listed only) |
| `x` | `3` | `0.000` | `0.333` | `0.000` | `1 / 2` | `n < 20` (listed only) |
| `@136;` | `1` | `0.000` | `0.000` | `0.000` | `0 / 1` | `n < 20` (listed only) |

**Top substitutions (`ZL -> nomodel`):** `a->o` 17, `o->a` 15, `ch->sh` 10, `s->r` 10, `ch->e` 9, `e->ch` 8, `sh->ch` 7, `f->p` 6, `y->m` 6, `t->k` 5, `r->n` 5, `r->l` 5, `i->e` 4, `o->e` 4, `e->o` 4.  
**Top insertions (`nomodel`):** `<sp>` 35, `o` 19, `e` 17, `a` 13, `i` 10, `l` 9, `d` 9, `ch` 8, `y` 7.

### Remaining error breakdown (O7, `nomodel` vs `v1pub` / `v1map`)

| Error Type | `v1pub` Edits (Share) | `v1map` Edits (Share) | `nomodel` Edits (Share) |
|---|---|---|---|
| `edge deletion run` | `563` (`0.279`) | `401` (`0.268`) | `381` (`0.316`) |
| `other substitution` | `459` (`0.228`) | `261` (`0.174`) | `189` (`0.157`) |
| `deletion (common glyph)` | `291` (`0.144`) | `290` (`0.193`) | `176` (`0.146`) |
| `insertion` | `223` (`0.111`) | `170` (`0.113`) | `129` (`0.107`) |
| `word break deleted` | `98` (`0.049`) | `90` (`0.060`) | `128` (`0.106`) |
| `word break inserted` | `62` (`0.031`) | `72` (`0.048`) | `35` (`0.029`) |
| `deletion (gallows/bench)` | `44` (`0.022`) | `36` (`0.024`) | `34` (`0.028`) |
| `o/a` | `42` (`0.021`) | `30` (`0.020`) | `32` (`0.027`) |
| `word break vs glyph` | `104` (`0.052`) | `49` (`0.033`) | `28` (`0.023`) |
| `gallows/bench` | `41` (`0.020`) | `34` (`0.023`) | `25` (`0.021`) |
| `rare glyph` | `24` (`0.012`) | `20` (`0.013`) | `19` (`0.016`) |
| `ch/sh` | `35` (`0.017`) | `27` (`0.018`) | `17` (`0.014`) |
| `y/o` | `24` (`0.012`) | `14` (`0.009`) | `7` (`0.006`) |
| `deletion (rare glyph)` | `5` (`0.002`) | `5` (`0.003`) | `7` (`0.006`) |
| **Total edits** | **`2,015`** | **`1,499`** | **`1,207`** |

Even after `v2` cropping, `edge deletion run` remains the single largest remaining error bucket (`381 / 1,207 = 31.6%` of `nomodel` edits, vs `563` in `v1pub` and `401` in `v1map`), followed by `other substitution` (`15.7%`), `deletion (common glyph)` (`14.6%`), `insertion` (`10.7%`), and `word break deleted` (`10.6%`). Note also that `word break deleted` rose slightly (`90` in `v1map` -> `128` in `nomodel`), making space deletion vs insertion asymmetric (`128` deleted vs `35` inserted).

---

## 7. Clipping Diagnostics (`results108/clipping108.json`, O4)

From `results108/clipping108.json`:

| Scope | Crop Rule | `n` Lines | Clipped Lines | Share Clipped | Left Clipped | Right Clipped |
|---|---|---|---|---|---|---|
| Test (`257` lines) | `published_r46` (Round 46 crops) | `257` | `134` | **`0.521`** (`0.5214`) | `0.296` | `0.327` |
| Test (`257` lines) | `r46_rule_at_map_row` | `257` | `62` | **`0.241`** (`0.2412`) | `0.136` | `0.140` |
| Test (`257` lines) | `v2` (ink-derived crop) | `257` | `49` | **`0.191`** (`0.1907`) | `0.113` | `0.109` |
| All mapped (`3,460` lines) | `r46_rule_at_map_row` | `3,460` | `1,012` | **`0.292`** (`0.2925`) | `0.154` | `0.168` |
| All mapped (`3,460` lines) | `v2` (ink-derived crop) | `3,460` | `677` | **`0.196`** (`0.1957`) | `0.117` | `0.094` |

As noted in `clipping108.json`, the Otsu ink-band clipping check cannot distinguish text from an adjacent drawing or paint edge, so a crop ending beside an illustration counts as clipped.

---

## 8. Book Reading Coverage & Disagreement Queue (`book_reading108.json`, `disagreements108.json`)

**Important provenance note:** Both `results108/book_reading108.json` and `results108/disagreements108.json` currently record `"reader": "v1map_v2"` (the Round 46 model reading the v2 crops, greedy decoding), **not** `nomodel` or `full`.

- **`results108/book_reading108.json`** (`label`: `"Machine reading (round 108 OCR v2), not a transcription"`, greedy):
  - Coverage: **`171` pages**, **`5,745` lines**, **`153,613` predicted units**.
  - Line kinds: `3,463` `zl_line` (mapped ZL lines + 3 `r17` fallback lines; all `3,463` have `zl` and `rf1b`), `2,282` `unmapped_row` (map `unmapped` rows).
  - Independence flags: `seen_in_training = True` on `2,754` lines; `seen_in_training = False` on `2,991` lines (`page_has_training_lines = False` on `799` lines across the `27` non-training val/test pages; `True` on `4,946` lines across the `144` training pages).
  - Unit confidence (max softmax prob over CTC span): line `mean_conf` mean `0.6115`, median `0.9439` (min `0.0000`, max `0.9992`); line `min_conf` mean `0.3909`, median `0.4360`.
- **`results108/disagreements108.json`** (non-training pages only, `reader = "v1map_v2"`, "candidates, not certified"):
  - Total candidates: **`634`** across **`27`** non-training pages (`605` class `a` where `ZL = RF1b`, `29` class `b` where `ZL != RF1b`).
  - Clean context (both adjacent ZL neighbors matched): **`312`** candidates (`290` class `a`, `22` class `b`).
  - Confidence range: `0.1816–1.0000` (all median `0.9012`, clean median `0.8350`).
  - Most frequent clean-context `(ZL -> machine)` pairs: `o->a` (22), `ch->sh` (18), `sh->ch` (13), `s->r` (12), `t->k` (10), `y->o` (9), `ch->e` (9), `r->n` (8), `l->r` (8), `a->o` (7).

---

## 9. Dated Deviations from Preregistration

1. **Deviation 1 (2026-11-22, `scripts108/1082_train.py` lines 25–30):** On CPU under background host load (load 27–30), one `big`-model update took `1.26 s` instead of the benchmarked `0.12 s`. Before any v2 test reading, the training schedule was reduced from `30,000` synthetic lines and `10–40` full-pool epochs (lag `8`) to **`20,000` synthetic lines** and **epochs of `1,000` updates** (reshuffled pass so every line is seen before repeats), **max `12` epochs** (`8` for nulls), **min `6`**, **lag `4`**.
2. **Deviation 2 (2026-11-22, `scripts108/synth108.py` lines 55–59):** The preregistered wordbank segmentation rule (ZL word count `= 1 +` ink gaps `>= 6 px`) matched `0` of `600` inspected lines. It was replaced by taking the `n_words - 1` widest gaps (`>= 2 px`, rows 30–53 exceeding `median + 0.25`) accepted when the narrowest selected gap is `>= 8 px` and `>= 1.3x` the widest remaining gap, yielding `481` lines / `3,755` words.
3. **Deviation 3 (2026-11-22, `scripts108/common108.py` lines 154–266 & `1080_build_lines.py` line 62–69):** Because line-map row spans `[x0, x1]` can span full page width including drawings, `crop_v2` first restricts `[x0, x1]` via `text_extent` / `text_mask` (connected components meeting the core text band, height `<= 1.8p`, width `<= 5p`, clusters with `< 3p` gaps and `>= 0.8p` text columns), extends using `text_mask` rather than raw `inked_cols`, and caps fitted centre-line drift from `cy` at `+-0.35p`. `crop_r46` in `1080_build_lines.py` also uses `(tx0, tx1)` (`text_extent`) rather than raw `(x0, x1)` for mapped/row lines.
4. **Deviation 4 (2026-11-23, downstream evaluation state):** Training completed for all 12 runs, and `1090_tables.py` was run to generate `results108/tables108.md` and `results108/summary108.json`, but test scoring (`1083_read.py` / `1084_score.py`) was only executed for `nomodel` and the `v1*` baselines (`v1pub`, `v1map`, `v1map_v2`, `v1map@lm`). `full`, the remaining ablations, `null0..2` test scores, `control108.json` (C1 test), `1085_heads.py`, `1086_lm.py` on `nomodel`/`full`, and `1087_rare_glyphs.py` (`O6`) remain unexecuted, and `book_reading108.json` / `disagreements108.json` reflect `v1map_v2`.

---

## 10. Honest Limits and Caveats

- **External / untracked model artifacts:** Trained checkpoints, synthetic wordbank, cached line crops, regenerated darkness maps, raw readings, and training logs live in `DATA_ROOT/var/round108/` (external to git, untracked). Committed/worktree outputs are the JSON/PNG/Markdown summaries in `results108/` and `scripts108/`.
- **Incomplete test-set ablation & control coverage:** Because `full`, `noline`, `nodata`, `noaug`, `nosyn`, `null0..2`, and `control108.json` were not scored on the held-out test set, component-level ablations (`O3`) and formal test-set `C1`/`N1` gate calls cannot yet be closed; current v2 test claims rest on `nomodel` (`FULL - MODEL`), which passed `N2` (`z = -132.51`) and beat `v1pub` (`+0.0732 [+0.0075, +0.1469]`).
- **Book reading / disagreement queue reader mismatch:** `book_reading108.json` and `disagreements108.json` currently contain `v1map_v2` readings (`0.1353` test CER), not `nomodel` (`0.1094`) or `full`.
- **Line-map circularity on test pages:** `data108/line_zl_map.v1.json` used Round 46's v1 CRNN against ZL lines `n-1, n, n+1` on all pages (test pages included) to place rows.
- **ZL training dependence:** All models are trained on ZL3b labels; lower CER vs ZL is agreement with ZL conventions and is not independent evidence for ZL.
- **Single seed & small validation set:** One seed per training run; `val` has only `93` lines on `9` pages (Hands 1 and 2 only), so `nomodel` (`0.0991`) vs `full` (`0.1054`) differs by less than the preregistered `0.01` noise threshold.
- **No handwritten Latin control:** As noted in `PREREG108_OCR_V2.md`, no line-transcribed handwritten Latin benchmark was available in the repo.
- **CPU-only compute:** Training and evaluation ran strictly on CPU (`CUDA_VISIBLE_DEVICES=""`).
