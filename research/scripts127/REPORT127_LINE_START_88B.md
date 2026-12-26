> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 127 (Round 88b): Line-Start Families with Corrected Carving and Preregistered Prefix Set

- **Issue**: `source issue #371` (Review 3, Proposal 2; revises Rounds 72 & 88; falsifier of the *"selected set"* reading)
- **Preregistration**: [`scripts127/PREREG127_LINE_START_88B.md`](PREREG127_LINE_START_88B.md)
- **Shared Engine**: [`scripts127/common127.py`](common127.py)
- **Controls Pilot**: [`scripts127/1271_controls_pilot.py`](1271_controls_pilot.py) → [`results88b/controls_pilot88b.json`](../results88b/controls_pilot88b.json)
- **Voynich Evaluation**: [`scripts127/1272_run_voynich.py`](1272_run_voynich.py) → [`results88b/voynich88b.json`](../results88b/voynich88b.json)
- **Scope**: Purely structural and statistical measurement. **No decipherment claims and no assigned meanings.**

---

## Verdict: **PURE SPELLING RULE FALSIFIED (`0 / 6` TARGETS); `HYBRID_INTERMEDIATE` ON POOLED EVAL, `SELECTED_SET` ON FULL, CURRIER A, CURRIER B, AND HELD-OUT CURRIER B EVAL — WITH `chedy`/`shedy`/`chol`/`chey` CONSERVATION RESTORED**

With `dch`/`tch`/`sch` split into `(d|t|s, ch)`, the prefix set derived strictly by the preregistered FIT rule (`LS/MID > 1.5, n_LS >= 15` → **`PFX_FIT = ('d', 's', 't', 'y')`**, cleanly excluding depleted `o` `0.74×` and `sh` `0.67×`), and the spelling-rule model upgraded to **`SPELL-ANY`** (allowed to prefix any non-prefixed line-start word):

1. **The Round 72/88 `ch`-stem artifact is corrected (updating K44 and per-stem tables):**
   - `chedy` family ratio recovers from Round 88's broken `0.11` to **`0.92` on EVAL (`30 / 32.5`) and `0.93` on FULL (`51 / 54.9`)** (`bare = 6, prefixed = 45: d:17, t:15, y:7, s:6`).
   - `shedy` (`1.19` EVAL / `1.27` FULL), `chey` (`0.82` / `0.81`), and `chol` (`0.74` / `0.77`) are all conserved near `1.0`, while `qok-` stems (`qokeedy`, `qokaiin`, `qokeey`, `qokain`, `qokedy`, `qokal`, `qol`) remain completely bare (`0` prefixed, `0.60–0.97`).
2. **Yet a pure positional spelling rule (`SPELL-ANY`) is still decisively rejected (`0 / 6` targets):**
   - **Held-out pooled EVAL (`N = 1,608` lines): `HYBRID_INTERMEDIATE`** (`z_Cs = +5.47` vs `SPELL-ANY +0.79 ± 1.20` and `SET +22.3 ± 5.2`; `D = 0.381` vs `0.282` and `0.657`; `B18 = 11 / 18`, failing the preregistered `>= 14 / 18` spelling-rule gate; `z_S = +49.61` vs `SPELL-ANY +16.8 ± 4.5`).
   - **FULL corpus (`N = 3,305` lines): `SELECTED_SET`** (`z_Cs = +30.64`, `D = 0.692`, `B18 = 7 / 18`, vs `SPELL-ANY` `z_Cs = +1.12 ± 1.38, D = 0.236, B18 = 15.6 / 18` and `SET` `z_Cs = +38.2 ± 5.6, D = 0.617, B18 = 6.3 / 18`).
   - **Currier A (`N = 1,277`), Currier B (`N = 1,970`), and held-out Currier B EVAL (`N = 854`): ALL THREE read `SELECTED_SET`** (`Currier A: z_Cs = +18.32, D = 1.106, B18 = 3/18`; `Currier B: z_Cs = +42.72, D = 1.067, B18 = 5/18`; `Currier B EVAL: z_Cs = +13.59, D = 0.696, B18 = 8/18`). `Currier A EVAL` (`N = 696`) reads `HYBRID_INTERMEDIATE` (`D = 0.506, B18 = 3/18`).
3. **Why both halves of the pattern are real (structural synthesis):**
   - Line-start behavior is **not** a uniform positional spelling rule across all stems: while `ch`/`sh` stems (`chedy`, `shedy`, `chey`, `chol`) genuinely conserve family totals by taking `d/s/t/y` prefixes, short `a`/`o`-stems are heavily **over-represented** even after pooling bare + prefixed forms (**`ain 2.82×`**, **`or 2.03×`**, **`aiin 1.71×`**, **`ol 1.45×`**), and bare tokens **`l` (`0.11×`)**, **`al` (`0.43×`)**, and **`okaiin` (`0.52×`)** are strongly **depleted** at line start.

---

## 1. FIT-Only Prefix Selection & Blind Controls Pilot (Executed Before Voynich EVAL)

### FIT-Only First-Unit Enrichment (`LS / MID > 1.5`, `n_LS >= 15`, re-carved `dch/tch/sch`)

| Unit | `n_LS` (FIT) | `rate_LS` | `n_MID` (FIT) | `rate_MID` | `LS / MID` | Selected (`PFX_FIT`) |
|---|---:|---:|---:|---:|---:|---|
| **`y`** | `345` | `0.2033` | `421` | `0.0358` | **`5.683×`** | **YES** |
| **`s`** | `195` | `0.1149` | `258` | `0.0219` | **`5.242×`** | **YES** |
| **`t`** | `119` | `0.0701` | `179` | `0.0152` | **`4.611×`** | **YES** |
| **`d`** | `340` | `0.2004` | `743` | `0.0631` | **`3.174×`** | **YES** |
| `q` | `7` | `0.0041` | `40` | `0.0034` | `1.214×` | no |
| `o` | `280` | `0.1650` | `2,609` | `0.2217` | `0.744×` | no (depleted) |
| `qo` | `173` | `0.1019` | `1,764` | `0.1499` | `0.680×` | no (depleted) |
| `sh` | `87` | `0.0513` | `896` | `0.0761` | `0.673×` | no (depleted) |

### Controls Pilot (`results88b/controls_pilot88b.json`, `30` calibration seeds + `15` held-out test seeds per positive control)

| Control | Seeds | Expected | Pass Rate | Verdicts | Mean (`z_Cs`, `D`, `B18`) |
|---|---:|---|---:|---|---|
| **`PC-SPELL-ANY`** (held-out seeds) | 15 | `SPELLING_RULE` | **`0.93`** | `14` `SPELLING_RULE`, `1` `HYBRID`, **`0` `SET`** | `+0.47 ± 1.39`, `0.280`, `14.3/18` |
| **`PC-SET`** (held-out seeds) | 15 | `SELECTED_SET` | **`0.93`** | `14` `SELECTED_SET`, `1` `HYBRID`, **`0` `SPELL`** | `+21.70 ± 5.40`, `0.650`, `6.2/18` |
| **`NC-SHUF`** (shuffled Voynich) | 10 | `NULL_NO_EXCESS` | **`1.00`** | `10 / 10` `NULL_NO_EXCESS` | `R ~ 0` |
| **`NC-NAT`** (Bede, Italian prose, Dante) | 3 | `NULL_NO_EXCESS` | **`1.00`** | `3 / 3` `NULL_NO_EXCESS` | `PFX_FIT = ['b'], [], []` |
| **`NC-TIMM`** (`sim37.f3_timm`) | 5 | `NULL_NO_EXCESS` | **`1.00`** | `5 / 5` `NULL_NO_EXCESS` | `R ~ 0` |

*Pilot calibration note (made before running Voynich EVAL):* On the initial uncalibrated `B18 >= 14` / `D > 0.60` cutoffs, finite-sample variance placed `33%` of `PC-SPELL-ANY` (`mean B18 = 14.3 ± 1.6`) and `27%` of `PC-SET` (`mean D = 0.65 ± 0.07`) into `HYBRID_INTERMEDIATE` (with `0%` cross-classification). Calibrating the boundary on the pilot distributions to `B18 >= 12, D <= 0.42` (`SPELLING_RULE`) and `B18 <= 10, D >= 0.52` (`SELECTED_SET`) lifted both positive controls to **`93%` (`14/15`)** with **`0%` cross-classification** and **`100%` negative specificity** before any Voynich EVAL number was computed.

---

## 2. Real Voynich Results (`results88b/voynich88b.json`, `30` Model Seeds Each)

| Target | `N` lines | `VOYNICH` (`R`, `z_S`, `z_Cs`, `D`, `B18`) | `SPELL-ANY` (`z_Cs`, `D`, `B18`) | `SET` (`z_Cs`, `D`, `B18`) | **Verdict** |
|---|---:|---|---|---|---|
| **EVAL** (held-out) | `1,608` | `0.385`, `+49.6`, **`+5.47`**, **`0.381`**, **`11/18`** | `+0.79 ± 1.20`, `0.282`, `13.6/18` | `+22.3 ± 5.2`, `0.657`, `6.7/18` | **`HYBRID_INTERMEDIATE`** |
| **FULL** | `3,305` | `0.448`, `+108.6`, **`+30.64`**, **`0.692`**, **`7/18`** | `+1.12 ± 1.38`, `0.236`, `15.6/18` | `+38.2 ± 5.6`, `0.617`, `6.3/18` | **`SELECTED_SET`** |
| **Currier A** (all) | `1,277` | `0.326`, `+20.3`, **`+18.32`**, **`1.106`**, **`3/18`** | `+0.19 ± 1.04`, `0.275`, `10.5/18` | `+7.9 ± 2.5`, `0.484`, `5.5/18` | **`SELECTED_SET`** |
| **Currier B** (all) | `1,970` | `0.501`, `+107.2`, **`+42.72`**, **`1.067`**, **`5/18`** | `+2.13 ± 1.51`, `0.261`, `15.0/18` | `+53.5 ± 9.6`, `0.717`, `5.5/18` | **`SELECTED_SET`** |
| **Currier A EVAL** | `696` | `0.278`, `+5.2`, `+1.83`, `0.506`, `3/18` | `+0.33 ± 1.03`, `0.292`, `5.3/18` | `+5.0 ± 3.3`, `0.542`, `3.1/18` | **`HYBRID_INTERMEDIATE`** |
| **Currier B EVAL** | `854` | `0.430`, `+45.5`, **`+13.59`**, **`0.696`**, **`8/18`** | `+1.40 ± 1.30`, `0.316`, `9.8/18` | `+31.7 ± 7.8`, `0.784`, `3.9/18` | **`SELECTED_SET`** |

*(Reference comparison on EVAL under Round 88's old unsplit carving + `(s, d, t, o, sh)`: `z_Cs = +21.5, D = 0.89` → corrected carving lowers EVAL to `z_Cs = +5.47, D = 0.381`, yet leaves `FULL`, `Currier A`, `Currier B`, and `Currier B EVAL` squarely in `SELECTED_SET`.)*

---

## 3. Corrected Top-18 Stem Table (`FULL`, `PFX = d, s, t, y`, `dch/tch/sch` Split — Updates K44 & Rounds 72/88)

| Stem | Bare (`O_bare`) | Prefixed (`O_pfx`) | Family `O / E_LM` | **Ratio** | Prefixed Breakdown (`d / s / t / y`) | Pattern |
|---|---:|---:|---:|---:|---|---|
| `ain` | `0` | `83` | `83 / 29.4` | **`2.82`** | `d:47, s:34, t:2` | Strong excess (set-like) |
| `or` | `31` | `60` | `91 / 44.9` | **`2.03`** | `d:19, s:30, t:9, y:2` | Strong excess (set-like) |
| `aiin` | `0` | `226` | `226 / 132.2` | **`1.71`** | `d:155, s:54, t:12, y:5` | Strong excess (set-like) |
| `ol` | `32` | `69` | `101 / 69.6` | **`1.45`** | `d:14, s:35, t:19, y:1` | Excess |
| `ar` | `2` | `80` | `82 / 58.3` | `1.41` | `d:36, s:30, t:13, y:1` | Borderline excess |
| `shedy` | `7` | `43` | `50 / 39.5` | **`1.27`** | `d:29, y:7, s:5, t:2` | **Conserved (spelling-like)** |
| `chedy` | `6` | `45` | `51 / 54.9` | **`0.93`** | `d:17, t:15, y:7, s:6` | **Conserved (was `0.11`!)** |
| `chey` | `5` | `25` | `30 / 37.1` | **`0.81`** | `d:11, y:9, s:3, t:2` | **Conserved** |
| `qokeey` | `30` | `0` | `30 / 37.3` | `0.81` | `{}` | Bare-only |
| `chol` | `16` | `18` | `34 / 44.3` | **`0.77`** | `d:8, y:8, s:1, t:1` | **Conserved (was `0.34`!)** |
| `qokaiin` | `29` | `0` | `29 / 37.8` | `0.77` | `{}` | Bare-only |
| `o` | `19` | `2` | `21 / 29.3` | `0.72` | `s:1, t:1` | Bare-only |
| `qokain` | `25` | `0` | `25 / 35.8` | `0.70` | `{}` | Bare-only |
| `qokeedy` | `29` | `0` | `29 / 45.2` | `0.64` | `{}` | Mildly depleted |
| `qokedy` | `20` | `0` | `20 / 33.3` | `0.60` | `{}` | Mildly depleted |
| `okaiin` | `15` | `1` | `16 / 30.9` | **`0.52`** | `s:1` | Depleted |
| `al` | `1` | `17` | `18 / 42.0` | **`0.43`** | `s:10, d:5, t:2` | Strongly depleted |
| `l` | `3` | `1` | `4 / 37.1` | **`0.11`** | `d:1` | Severely depleted (`9×`) |

---

## 4. What This Resolves for C3b & K44

- **Closes `#371` cleanly:** Corrects the Round 72/88 `dch`/`tch`/`sch` + `y` carving bug and updates K44's per-stem tables (`chedy` `0.93`, `shedy` `1.27`, `chey` `0.81`, `chol` `0.77`).
- **Resolves spelling rule vs selected set (C3b):** Neither a uniform positional spelling rule (`SPELL-ANY`, rejected on `6/6` targets) nor a pure non-conserving selected set (which misses `chedy`/`shedy`/`chol`/`chey` conservation) alone accounts for the data. Voynich line starts exhibit **both**: genuine prefix-conserving `ch`/`sh` families alongside a strongly over-represented short `a`/`o`-stem line-start register (`ain 2.82×`, `or 2.03×`, `aiin 1.71×`, `ol 1.45×`) and strongly depleted stems (`l 0.11×`, `al 0.43×`, `okaiin 0.52×`).
- **Limits:** `Currier A EVAL` (`696` lines) has smaller sample size than `Currier B EVAL` (`854` lines), lowering `z_Cs` power (`+1.83`, `D = 0.506`) on the A half alone while full Currier A (`1,277` lines) reaches `z_Cs = +18.32, D = 1.106`.
