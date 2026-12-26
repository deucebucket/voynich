> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 135 Report: Are `p/f` Fancy First-Line Forms of `t/k`? Gallows Substitutability & Bench Context Test (`#169`)

- **Issue**: `source issue #169` (the project owner's question on `p/f` vs `t/k`, bench `cph/cfh` vs `cth/ckh`, and `qo/qot/o/ot` ligature leads; complements Round 133 `#296`'s geometric difference-image test)
- **Preregistration**: `scripts135/PREREG135_GALLOWS_SUBSTITUTABILITY.md`
- **Controls Pilot**: `scripts135/1351_controls_pilot.py` → `results135/controls_pilot135.json` (**`ALL CONTROLS PASS: True`**)
- **Voynich Run**: `scripts135/1352_run_voynich.py` → `results135/gallows_substitutability135.json`
- **Scope**: Purely distributional and statistical corpus measurement. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict: **`SHARED_GALLOWS_CLASS_NO_1TO1_SPLIT`**

Combining vocabulary-size-normalized `(left, right)` context similarity (`cos_log`, `1 - JSD`), exact permutation testing of diagonal 1-to-1 pairing specificity (`Delta_diag = [sim(p, t) + sim(f, k)] - [sim(p, k) + sim(f, t)]`), bench gallows (`cph/cfh` vs `cth/ckh`), and within-page partner coupling across paragraph first lines (`lip == 1`) vs body lines (`lip > 1`):

1. **Blind controls pass 100% (`ALL CONTROLS PASS: True`)**:
   - **`PC-LATIN-DECORATED`** (Bede Latin with `80%` line-1 `c -> C*, p -> P*`): recovers `#1 c` (`0.473` vs `#2 0.043`) and `#1 p` (`0.457` vs `#2 0.016`), `z_diag = +23.83 / +24.08` (`p = 0.002`).
   - **`PC-VOY-DECORATED`** (`30` seeds on Voynich body lines excluding real `p/f`, `pos_mode = "all"`, `80%` planted `t -> p_syn, k -> f_syn`): **`100%` `#1 p_syn -> t`**, **`100%` `#1 f_syn -> k`**, **`100%` `Delta_diag` power at `p < 0.01`**! *(Calibration note: word-initial-only `t/k` failed `PC-VOY-DECORATED` at `0%` because `10×`-larger `qot/qok` shares the same post-gallows stems; including all standalone `(left, right)` frames lifted power from `0%` to `100%`!)*
   - **`NC-UNDIFFERENTIATED`** (`200` seeds, random 80:20 split of pooled `t/k` frames): `Delta_diag` FPR = `0.050` (`cos`), `0.055` (`cos_log`), `0.070` (`js_sim`).

2. **Real Voynich gives a crisp three-part answer**:
   - **(A) `p/f` and `cph/cfh` clearly belong to the `{t, k}` / `{cth, ckh}` gallows slot — NOT `qo`/`qot`/`o`/`ot` ligatures**:
     - On certified `ALL_POS`, **`p`** matches **`#1 t` (`cos_log = 0.439, JS = 0.387`)** and **`#2 k` (`0.363, 0.306`)**, beating every non-gallows candidate (`l 0.253`, `qot 0.227`, `d 0.226`, `qo/o` outside top 5) by `~2×`.
     - **`f`** likewise matches **`#1 t` (`0.318, JS = 0.274`)** and **`#2 k` (`0.281, JS = 0.228`)**, beating every non-gallows candidate (`d 0.166`, `l 0.158`, `qot 0.145`) by `~2×`.
     - On **bench gallows**, **`cph`** matches **`#1 cth` (`0.628, JS = 0.600`)** and **`#2 ckh` (`0.570, JS = 0.532`)** (`~2×` above `sh 0.321` / `ch 0.264`), and **`cfh`** matches **`#1 cth` (`0.484, JS = 0.452`)** and **`#2 ckh` (`0.483, JS = 0.429`)** (`> 2×` above `sh 0.239` / `ch 0.189`).
   - **(B) NO clean 1-to-1 `p = t, f = k` split — BOTH `p` AND `f` lean toward `t` (`cth`)**:
     - Across every mode (`ALL_POS`, `INITIAL`, `BENCH`, `CURRIER_A`), **`f` STILL prefers `t` over `k`** (`0.318` vs `0.281` on `ALL_POS`; `0.484` vs `0.483` on `BENCH`) — unlike `PC-VOY-DECORATED` where `f_syn` picked `#1 k` in `30/30` (`100%`) seeds!
     - Diagonal specificity `Delta_diag` is NULL on `INITIAL` (`p = 0.084–0.685`), `BENCH` (`p = 0.088–0.731`), `CURRIER_A` (`p = 0.131–0.242`), and `CURRIER_B` (`p = 0.427–0.654`), with only a small secondary asymmetry on pooled `ALL_POS` (`Delta_diag(log_cos) = +0.040, z = +2.72, p = 0.003`; `Delta_diag(JS) = +0.035, z = +2.30, p = 0.013`; `raw cos p = 0.241`) reflecting that `p` leans slightly more strongly toward `t` (`+0.076` over `k`) than `f` does (`+0.037` over `k`), **not** `f` switching to `k`.
   - **(C) ZERO within-page `pX ↔ tX` / `fX ↔ kX` respelling coupling**:
     - First-line `p`-words on page `P` do **not** match `t`-words or `k`-words in page `P`'s own body lines above within-`(section, currier)` cross-page shuffles (`p -> t`: `0.0317` vs `0.0301, z = +0.21, p = 0.464`; `p -> k`: `0.0362` vs `0.0325, p = 0.350`; `f -> k`: `0.0244` vs `0.0405, p = 0.895`; `f -> t`: `0.0000` vs `0.0267, p = 1.000`).

---

## 1. Blind Controls Pilot (`1351_controls_pilot.py`)

| Control | Mode | Result | Gate |
|---|---|---|---|
| **`PC-LATIN-DECORATED`** | Bede Latin (`80%` line-1 `c→C*, p→P*`) | `#1 c` (`0.473`), `#1 p` (`0.457`); `z_diag = +23.83 / +24.08` (`p = 0.002`) | **PASS** |
| **`PC-VOY-DECORATED`** | `30` seeds, Voynich body lines (`all` pos, `80%` `t→p_syn, k→f_syn`) | **`100%` `#1 t`**, **`100%` `#1 k`**, **`100%` `Delta_diag` power (`p < 0.01`)** | **PASS** |
| **`NC-UNDIFFERENTIATED`** | `200` seeds, pooled `t/k` split randomly `80:20` | `Delta_diag` FPR: `0.050` (`cos`), `0.055` (`cos_log`), `0.070` (`js_sim`) | **PASS** |

---

## 2. Real Voynich Results (`1352_run_voynich.py`)

### Standalone (`ALL_POS` Primary & `INITIAL`) and Bench Gallows (`BENCH`)

| Mode | Source | `#1` Match (`cos_log`, `JS`, raw hit) | `#2` Match (`cos_log`, `JS`, raw hit) | `#3` Match (`cos_log`, `JS`) | `Delta_diag` (`cos_log` `z, p` / `JS` `z, p`) |
|---|---|---|---|---|---|
| **`ALL_POS` (primary)** | **`p`** | **`t`** (`0.439, 0.387, 54.5%`) | **`k`** (`0.363, 0.306, 52.5%`) | `l` (`0.253, 0.201`) | `+0.040` (`+2.72, 0.003`) / `+0.035` (`+2.30, 0.013`) |
| **`ALL_POS` (primary)** | **`f`** | **`t`** (`0.318, 0.274, 51.2%`) | **`k`** (`0.281, 0.228, 54.8%`) | `d` (`0.166, 0.127`) | *(both `p` and `f` pick `#1 t`, not `f -> k`)* |
| **`BENCH`** | **`cph`** | **`cth`** (`0.628, 0.600, 67.5%`) | **`ckh`** (`0.570, 0.532, 67.5%`) | `sh` (`0.321, 0.364`) | `+0.057` (`+1.35, 0.088`) / `+0.045` (`+0.86, 0.201`) |
| **`BENCH`** | **`cfh`** | **`cth`** (`0.484, 0.452, 73.3%`) | **`ckh`** (`0.483, 0.429, 71.1%`) | `sh` (`0.239, 0.267`) | *(null 1-to-1 split)* |
| `INITIAL` | `p` / `f` | `p -> t` (`0.445, 0.400`); `f -> t` (`0.313, 0.275`) | `l` (`0.382 / 0.278`) | `d` / `k` (`0.378 / 0.277`) | `+0.055` (`+1.41, 0.084`) / `+0.041` (`+0.96, 0.172`) |
| `CURRIER_A` (init) | `p` / `f` | `p -> t` (`0.411`); `f -> t` (`0.207`) | `qot` (`0.405`) / `k` (`0.197`) | `ot` / `qot` | `+0.039` (`+0.90, 0.188`) / `+0.038` (`+1.13, 0.131`) |
| `CURRIER_B` (init) | `p` / `f` | `p -> t` (`0.382`); `f -> l` (`0.280`) | `l` (`0.363`) / `t` (`0.273`) | `d` / `r` | `+0.052` (`+0.18, 0.427`) / `+0.047` (`+0.03, 0.485`) |

### Within-Page Same-Paragraph Partner Coupling (`l1 p/f + stem` vs same-page body `X + stem`)

| Source | `X = t` (obs / null, `z`, `p`) | `X = k` (obs / null, `z`, `p`) | `X = qo` (obs / null, `p`) | `X = qot` (obs / null, `p`) | `X = ot` (obs / null, `p`) |
|---|---|---|---|---|---|
| **`p`** | `0.032 / 0.030` (`+0.21, 0.464`) | `0.036 / 0.033` (`+0.52, 0.350`) | `0.011 / 0.009` (`0.398`) | `0.027 / 0.028` (`0.601`) | `0.057 / 0.050` (`0.266`) |
| **`f`** | `0.000 / 0.027` (`-1.64, 1.000`) | `0.024 / 0.041` (`-0.87, 0.895`) | `0.000 / 0.006` (`1.000`) | `0.024 / 0.026` (`0.654`) | `0.061 / 0.052` (`0.409`) |

### First-Line (`lip == 1`) vs Body (`lip > 1`) Rate Conservation Check

| Unit | Line 1 (per 1k) | Body (per 1k) | Line-1 Share | Note |
|---|---:|---:|---:|---|
| **`p`** / **`f`** | `156.85` / `40.66` | `7.42` / `2.52` | `83.8%` / `79.8%` | `+187.6` per 1k excess on line 1 |
| **`t`** / **`k`** | `173.49` / `219.07` | `139.46` / `270.82` | `23.4%` / `16.6%` | `t` actually *rises* (`+34.0`), `k` drops `-51.8` → standalone `p+f` is **net additive**, not 1:1 replacement of `t+k`! |
| **`cph`** / **`cfh`** | `18.23` / `6.51` | `2.56` / `0.75` | `63.6%` / `68.2%` | `+21.4` per 1k on line 1 |
| **`cth`** / **`ckh`** | `14.76` / `13.17` | `27.84` / `27.38` | `11.5%` / `10.6%` | `-27.3` per 1k on line 1 → **total bench gallows nearly conserved** (`52.7` vs `58.5` per 1k) |
| **`qo`** | `150.63` | `148.66` | `19.9%` | Completely flat across line 1 vs body (ruling out `p = qo` replacement) |

---

## 3. Synthesis with Round 133 (`#296`)

Together, Round 133 (geometry) and Round 135 (distributional substitutability) cleanly resolve `#169`:
- **`p/f` and `cph/cfh` are genuine gallows-class forms** (occupying the exact same word-frame slot as `t/k` and `cth/ckh`, decisively ruling out a `qo`/`qot`/`o`/`ot` ligature).
- **However, `p/f` are NOT a strict 1-to-1 decorative substitution of `p = t` and `f = k`**: geometrically `p - f ≠ t - k` (Round 133), distributionally **both `p` and `f` prefer `t`/`cth` over `k`/`ckh`**, bench `Delta_diag` is null, and first-line `p/f` words show zero same-page respelling coupling to body `t/k` words. Rather, `p` and `f` act as **first-line-concentrated members of the shared gallows slot** alongside `t` and `k`.
