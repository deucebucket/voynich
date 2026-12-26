# Round 108B — OCR v2 Final Evaluation, Controls, Ablations, Book Reading & Rare-Glyph Audit (`#475`)

- **Date:** 2026-11-23
- **Parent Interim Report (preserved intact):** `scripts108/REPORT108_OCR_V2.md` (tag `round-108-interim`)
- **Primary Outputs:** `results108/summary108.json`, `results108/tables108.md`, `results108/control108.json`, `results108/score_{full,noaug,nodata,noline,nosyn,null0,null1,null2,full@lm,nomodel@lm}.json`, `results108/heads_full.json`, `results108/lm_{full,nomodel}.json`, `results108/book_reading108.json` (refreshed with `full`), `results108/disagreements108.json`, `results108/rare_glyphs108.json`, `results108/rare_glyphs_crops.png`.
- **Ledger Row 52 Remediation:** Closes every pending gate and evaluation item from `REPORT108_OCR_V2.md` on the **exact same frozen 18-page / 257-line Round-46 held-out test denominator** (`11,037` ZL-with-spaces reference chars; `9,181` ZL glyph-only chars; `9,187` RF1b glyph-only chars).
- **Strict Scope:** Glyph-shape and line-image transcription only — zero decipherment claims, zero assigned meanings.

---

## Executive Verdict

- **All preregistered instrument & null controls PASS (`C1/O1`, `N1`, `N2`):**
  - **Lima positive control (`O1`/`C1`, `control108.json`):** `209` test lines across `19` columns, **`CER = 0.0613` `[0.0489, 0.0769]`** (`0.0509` glyph-only), passing `<= 0.15` (Round 46 was `0.057`).
  - **Training label-shuffle nulls (`N1`):** `null0 = 0.7400`, `null1 = 0.7311`, `null2 = 0.7179` — all `>= 0.60` and `>= 2×` best (`0.217`), **PASS**.
  - **Evaluation shuffle null (`N2`, 30 seeds):** Best greedy (`noaug` `0.1086`) vs null `0.8364 ± 0.0055` (`min 0.8260`), **`z = -131.2`** (`ratio = 0.130`, below all 30 seeds; `full`: `z = -132.5`; `nomodel@lm`: `z = -137.6`), **PASS**.
- **OCR v2 decisively beats Round 46 v1 on the frozen 18-page test set (`257` lines):**
  - **`v2 FULL` reaches `CER = 0.1084` `[0.0786, 0.1543]`** (word accuracy `0.687`, paired improvement over `v1pub` `0.1826` = **`+0.0742` `[+0.0081, +0.1476]`**; glyph-only `0.105`; vs RF1b folded `0.110`; excluding shifted `f35r`/`f57r` `0.103`).
  - **`FULL - AUG` (`noaug`)** is best on validation (`0.100`) and virtually tied on test (**`0.1086` `[0.0807, 0.1505]`**, diff `+0.0739 [+0.0098, +0.1462]`, word acc `0.690`).
  - **`nomodel@lm`** achieves the lowest overall test CER at **`0.1072` `[0.0768, 0.1505]`** (diff **`+0.0754` `[+0.0094, +0.1504]`**, `N2 z = -137.6`).
- **Component attribution (exact ablation ladder):**
  1. **Corrected line-map rows alone** (`v1pub -> v1map`, no retraining): `0.1826 -> 0.1358` (`+0.047`).
  2. **Synthetic pretraining (`FULL - SYN`)** is strictly indispensable: removing it collapses test CER from `0.1084` to **`0.9226`** (`word acc = 0.000`).
  3. **Full training pool (`2,754` vs `800` lines, `FULL - DATA`)** accounts for **`-0.0212` CER** (`0.1296 -> 0.1084`).
  4. **v2 ink line crops (`FULL - LINE`)** add **`-0.0052` CER** (`0.1136 -> 0.1084`) and cut clipping from `0.521` (`v1pub`) / `0.241` (`v1map`) down to **`0.191`** (`0.196` book-wide).
  5. **Model capacity (`FULL - MODEL` = `0.1094`)** and **augmentation (`FULL - AUG` = `0.1086`)** are within `0.001` CER of `FULL` (`0.1084`).
  6. **Per-scribe heads (`1085_heads.py full`):** Hands `1, 2, 3` gave validation CER `0.1061` vs `0.1054` without heads -> **`kept = False`**.
- **Full-book reading (`1088_book.py full`, `book_reading108.json` & `disagreements108.json`):** Refreshed across all **`171` pages / `5,745` lines** using `v2 FULL`, reducing total disagreements from `634` (`v1map_v2`) to **`535`** (**`234` clean**).
- **Rare `@`-glyph transfer (`1087_rare_glyphs.py full`, `rare_glyphs108.json`):** `76` rare classes (`chance top1 = 0.0132, top5 = 0.0658`). Positive control on held-out unified font-v3 family passes **`top1 = 1.000, top5 = 1.000` (`n = 1,520`)**, confirming the classifier works on synthetic outlines, **but real manuscript transfer remains weak**: `non_training_lines` (`n = 15`) `top1 = 0.0667` (`5.1×` chance), `top5 = 0.3333` (`5.1×` chance); `all_lines` (`n = 68`) `top1 = 0.0294`, `top5 = 0.1029`.

---

## 1. Complete Held-Out Test & Ablation Table (`257` lines, `18` pages)

| Reader | Val CER | Test CER vs ZL (spaces) `[95% CI]` | Paired Diff vs `v1pub` `[95% CI]` | Glyph-only | vs RF1b folded | w/o `f35r`/`f57r` | Word Acc |
|---|---:|---|---|---:|---:|---:|---:|
| `v1pub` (Round 46 published) | — | **0.1826** `[0.132, 0.256]` | `+0.000` | 0.183 | 0.189 | 0.142 | 0.572 |
| `v1map` (corrected rows, no retrain) | 0.106 | **0.1358** `[0.102, 0.176]` | `+0.047 [-0.016, +0.120]` | 0.134 | 0.139 | 0.129 | 0.633 |
| `v1map@lm` | 0.102 | **0.1321** `[0.099, 0.172]` | `+0.050 [-0.012, +0.123]` | 0.130 | 0.134 | 0.126 | 0.645 |
| **`v2 FULL`** | 0.105 | **0.1084** `[0.079, 0.154]` | **`+0.074 [+0.008, +0.148]`** | 0.105 | 0.110 | 0.103 | 0.687 |
| **`FULL - AUG`** (best greedy on val) | 0.100 | **0.1086** `[0.081, 0.150]` | **`+0.074 [+0.010, +0.146]`** | 0.105 | 0.110 | 0.103 | **0.690** |
| `FULL - MODEL` (`nomodel`) | 0.099 | **0.1094** `[0.080, 0.155]` | `+0.073 [+0.008, +0.147]` | 0.105 | 0.110 | 0.103 | 0.683 |
| `FULL - LINE` | 0.101 | **0.1136** `[0.084, 0.159]` | `+0.069 [+0.003, +0.137]` | 0.109 | 0.115 | 0.107 | 0.673 |
| `FULL - DATA` (`800` train lines) | 0.103 | **0.1296** `[0.094, 0.170]` | `+0.053 [-0.011, +0.130]` | 0.126 | 0.132 | 0.123 | 0.636 |
| `FULL - SYN` (no synthetic pretrain) | 0.914 | **0.9226** `[0.917, 0.927]` | `-0.740 [-0.790, -0.666]` | 0.907 | 0.907 | 0.923 | 0.000 |
| **`nomodel@lm`** (`lam=0.2, beta=2.0`) | 0.096 | **0.1072** `[0.077, 0.151]` | **`+0.075 [+0.009, +0.150]`** | — | — | — | — |
| `full@lm` (`lam=0.2, beta=0.5`) | 0.101 | **0.1112** `[0.082, 0.156]` | `+0.071 [+0.005, +0.145]` | — | — | — | — |
| `null0` / `null1` / `null2` (`N1`) | 0.752–0.766 | **0.740 / 0.731 / 0.718** | — | — | — | — | — |

---

## 2. Per-Stratum Breakdown & Remaining Error Taxonomy (`O7`)

| Stratum | Lines | `v1pub` CER | Best `v2` CER |
|---|---:|---:|---:|
| `h1 \| herbal` | 123 | 0.156 | **0.131** |
| `h2 \| biological` | 43 | 0.159 | **0.082** |
| `h2 \| herbal` | 35 | 0.152 | **0.067** |
| `h3 \| stars` | 45 | 0.161 | **0.112** |
| `h5 \| herbal` | 11 | 0.730 | **0.145** |

- **Remaining errors (`1,199` edits on `noaug`):** Line-edge deletion runs remain the largest error source (`395` edits, `32.9%` vs `27.9%` in v1), followed by other substitutions (`187`, `15.6%`), common-glyph deletions (`180`, `15.0%`), insertions (`114`, `9.5%`), and deleted word breaks (`97`, `8.1%`). Top confusions: `a->o` (`15`), `s->r` (`14`), `o->a` (`14`), `t->k` (`12`), `ch->sh` (`8`), `ch->e` (`8`).
- **Clipping (`O4`):** Test lines drop from `0.521` (`v1pub`) and `0.241` (`v1map`) to **`0.191`** (`v2`); book-wide `0.292 -> 0.196`.
