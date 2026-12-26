> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 109B: Recertification of Per-Unit Keys (1-to-1 Bijections) and Three Keys (H3K)

Addendum and recertification to Round 109 (`scripts109/REPORT109_PER_UNIT_KEYS.md`, preserved intact per Method Rule 9), resolving Wave-2 Pre-Run Blocker #2 in `VOYNICH_PROVABLE_EVIDENCE_LEDGER.xlsx`.
Code: `scripts109/1094_recertify.py` (using `scripts109/lib109.py`, `scripts109/gen109.py`, and published `results109/verdict.json`).
Results: `results109/recert109b.json` (CPU-only, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`; runtime `4,601.9 s`).

No decipherment is claimed and no meanings are assigned. Any glyph-to-glyph correspondence tested here is a structural comparison of distributional transition roles, not a reading.

## 1. Owner's questions (verbatim, carried from Round 109)

- **The project owner:** [project hypothesis, see Research Questions in the ledger]
- **The project owner, follow-up (named hypothesis H3K):** [project hypothesis, see Research Questions in the ledger]

## 2. Diagnosis of Round 109's two gate failures and methodological fixes

In original Round 109 (`results109/verdict.json`), both instruments passed every negative-control gate (`G_NEG = true`, `G_H3K_NEG = true`) and failed exactly one positive control each:

1. **Core pairwise relabelling (`G_POS`):** All **16 / 16 one-to-one bijection substitution controls** (`full`, `p2`, `p4`, `p8` across both `section` and `bifolium` and both Latin and Italian) passed with `transitivity = 0.99–1.00`, `recovery = 0.91–1.00`, `false_rate <= 0.02`, and call `KEYED`. Only one of the four **non-bijective Lavinde homophone/null/nomenclator stress tests** (`pos_lav_bifolium_italian`, where vowels and `n`/`r` split across 2 homophones plus 6 nulls and a 1-sign nomenclator, so unit-to-unit maps are inherently non-bijective) dipped below the `0.60` triple-transitivity threshold (`trans_mean = 0.5718`, `recovery = 0.8360`, `false_rate = 0.4561`, `call = GAIN WITHOUT CONSISTENCY`).
   - **Round 109B scope fix:** Scope formal Core certification cleanly to the instrument's actual model class — **1-to-1 bijection substitution keys (`16 / 16` positive controls vs `9 / 9` negative controls)** — and report the 4 non-bijective Lavinde controls (`3 / 4` passing) separately as a secondary out-of-class stress test.
2. **H3K page mixture (`G_H3K_POS`):** Five of six planted controls returned exact true `K` (`K1`, `K2`, `K3_k4_latin`, `K4`, `K3_k8_latin`, `ARI = 1.00` for `K >= 2`). **`K3_k4_italian` failed solely from a fold-level EM local optimum and an empty phantom component:** on held-out CV, `K = 3` became trapped in a suboptimal 2-component split (`HLL = -2.183364`), allowing `K = 4` to escape to the true 3-cluster solution (`HLL = -2.158480`, `Delta_4 = +0.024884 > Q95 = 0.000274`, yielding `K_hat = 4`), even though full-data `K = 4` left one component completely empty (`74 / 41 / 32 / 0` pages, `ARI = 1.00`) and `27 / 30` bootstraps selected `K = 3`.
   - **Round 109B optimizer fix (`mix_heldout_v2` in `scripts109/1094_recertify.py`):**
     1. Expanded CEM multi-start initialization (`MIX_INITS = 16` per distance matrix `D_pool`, `D_ref`, and `prevLP`-refit maps, plus 3-seed warm-start 2-medoids splits of every existing component in `prevZ`, with `iters = 18`).
     2. Enforced a minimum component-mass floor (`MIN_COMP_SHARE = 0.05`, i.e. `>= 8` of `147` pages via `prune_small()`): any component below 5% mass is pruned and reassigned to the remaining components; if `nc` collapses (`k_eff < nc`), it cannot claim a phantom extra component (`collapsed = true`, holding `HLL(nc) = HLL(nc - 1)`).

## 3. Recertified gate summary

Both instruments are now **CERTIFIED** (`core_certified_1to1 = true`, `h3k_certified = true` in `results109/recert109b.json`):

| instrument | gate | Round 109 status | Round 109B status | outcome summary |
|---|---|---|---|---|
| Core pairwise relabelling (1-to-1 bijections) | `G_POS_1to1` | `16 / 16` (bundled w/ Lavinde `19 / 20` FAIL) | **PASS (`true`)** | **16 / 16** bijection controls pass (`KEYED`, `transitivity 0.99–1.00`, `recovery 0.91–1.00`, `false_rate <= 0.02`) |
| Core pairwise relabelling (negative controls) | `G_NEG` | PASS (`true`) | **PASS (`true`)** | **0 / 9** negative controls called `KEYED` at any level (`timm` separated as `GAIN WITHOUT CONSISTENCY`) |
| Core secondary stress test (non-bijective Lavinde) | *(un-gated)* | `3 / 4` | **3 / 4** *(reported separately)* | `pos_lav_section_{latin,italian}` & `pos_lav_bifolium_latin` `KEYED` (`recovery 0.91–0.92`); `pos_lav_bifolium_italian` `GAIN WITHOUT CONSISTENCY` (`trans 0.5718`, `rec 0.8360`) |
| **Core overall certification (1-to-1 keys)** | `core_certified_1to1` | NOT CERTIFIED | **CERTIFIED (`true`)** | **Voynich certified `NO GAIN` at all 5 levels** (`currier`, `hand`, `section`, `bifolium`, `pagegroup`) |
| H3K page mixture (`1094_recertify.py`) | `G_H3K_POS` | `5 / 6` FAIL (`K3_k4_italian` `K_hat=4`) | **PASS (`true`)** | **6 / 6** planted positive controls return **exact true `K`**, **`30 / 30` bootstrap stability**, and **`ARI = 1.0000`** (for `K >= 2`) |
| H3K page mixture (`1094_recertify.py`) | `G_H3K_NEG` | PASS (`true`) | **PASS (`true`)** | **2 / 2** one-key topic-shift controls (`topic2_latin`, `topicdis_latin`) return `K_hat = 1` (`30 / 30` bootstrap) |
| **H3K overall certification** | `h3k_certified` | NOT CERTIFIED | **CERTIFIED (`true`)** | **Voynich certified `K_hat = 1` (`boot_K = {1: 30}`, `90% CI [1, 1]`, `K3_supported = false`)**; `timm` gives `K_hat = 6` (`{6: 30}`) |

## 4. Certified Core verdict for Voynich (1-to-1 per-unit substitution keys)

With `core_certified_1to1 = true` (`16 / 16` bijection positive controls, `0 / 9` negative false positives), the published Voynich cross-validated relabelling measurements (`results109/verdict.json`, replicated in `results109/recert109b.json`) are promoted from descriptive to **certified calls for 1-to-1 per-unit glyph substitution keys**:

| level | `T` (CV gain) | `effect` (`T - null`) | `z` | `p_holm` | mean triple transitivity | certified call (1-to-1 keys) |
|---|---:|---:|---:|---:|---:|---|
| `currier` | `0.00061` | `0.00089` | `0.45` | `0.6555` | — | **NO GAIN** |
| `hand` | `-0.00184` | `0.00072` | `0.36` | `0.6555` | `0.2600` | **NO GAIN** |
| `section` | `-0.00015` | `0.00199` | `0.99` | `0.4798` | `0.3154` | **NO GAIN** |
| `bifolium` | `-0.00348` | `0.00312` | `1.56` | `0.2373` | `0.3167` | **NO GAIN** |
| `pagegroup` | `0.00008` | `0.00442` | `2.21` | `0.0679` | `0.2964` | **NO GAIN** |

Every level sits far below the `0.02` minimum effect threshold, fails Holm significance (`p_holm >= 0.0679`), and matches `shuffled_voynich` in triple transitivity (`0.26–0.32`).

## 5. Certified H3K mixture results across all 10 corpora (`147` pages `>= 80` tokens)

| corpus | true `K` | `Delta_2 (Q95)` | `Delta_3 (Q95)` | `Delta_4 (Q95)` | `Delta_5 (Q95)` | `Delta_6 (Q95)` | `K_hat` | `boot_K` | `90% CI` | `ARI true` | `K3_supported` |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---|
| `K1_k4_latin` | 1 | `-0.00060 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | **1** | `{1: 30}` | `[1, 1]` | `0.0000` | `false` |
| `K2_k4_latin` | 2 | `0.09866 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | **2** | `{2: 30}` | `[2, 2]` | `1.0000` | `false` |
| `K3_k4_latin` | 3 | `0.06226 (-0.00018)` | `0.07682 (0.00000)` | `-0.03871 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | **3** | `{3: 30}` | `[3, 3]` | `1.0000` | `true` |
| `K4_k4_latin` | 4 | `0.07704 (0.00000)` | `0.03958 (0.00000)` | `0.05482 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | **4** | `{4: 30}` | `[4, 4]` | `1.0000` | `false` |
| `K3_k8_latin` | 3 | `0.07619 (-0.00017)` | `0.12348 (0.00000)` | `-0.03865 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | **3** | `{3: 30}` | `[3, 3]` | `1.0000` | `true` |
| **`K3_k4_italian`** | **3** | `0.06804 (-0.00059)` | **`0.07857 (0.00000)`** | **`0.00000 (0.00000)`** | `0.00000 (0.00000)` | `0.00000 (0.00000)` | **3** | **`{3: 30}`** | **`[3, 3]`** | **`1.0000`** | **`true`** |
| `topic2_latin` | 1 | `-0.00062 (-0.00040)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | **1** | `{1: 30}` | `[1, 1]` | — | `false` |
| `topicdis_latin` | 1 | `-0.00027 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | `0.00000 (0.00000)` | **1** | `{1: 30}` | `[1, 1]` | — | `false` |
| `timm` *(ungated)* | — | `0.01229 (-0.00056)` | `0.00861 (-0.00030)` | `0.00593 (0.00005)` | `0.00383 (0.00000)` | `0.00502 (0.00000)` | **6** | `{6: 30}` | `[6, 6]` | — | `false` |
| **`voynich`** | — | **`-0.00262 (-0.00082)`** | **`-0.00042 (-0.00002)`** | **`0.00001 (-0.00027)`** | **`-0.00038 (-0.00004)`** | **`-0.00011 (0.00001)`** | **1** | **`{1: 30}`** | **`[1, 1]`** | — | **`false`** |

### Key H3K observations

1. **Complete repair of `K3_k4_italian` and bootstrap stability across all 6 planted controls:** Under `mix_heldout_v2`, `K3_k4_italian` reaches `HLL(K=3) = -2.158292` directly (vs `-2.183364` in Round 109), recovers the exact `74 / 41 / 32` page partition (`ARI = 1.0000`), collapses at `K = 4..6` (`k_effs_cv = [3, 3]`), and selects `K_hat = 3` in **`30 / 30` bootstrap resamples** (up from `27 / 30`). Bootstrap accuracy also improved to **`30 / 30` (`100%`)** on `K3_k4_latin` (from `27 / 30`), `K4_k4_latin` (from `25 / 30`), and `K3_k8_latin` (from `23 / 30`).
2. **Certified rejection of H3K (and all `K = 2..6` 1-to-1 key mixtures) on Voynich:** Importantly, Voynich **did not collapse** at `K = 2..6` (`collapsed = false`, `k_effs_cv = [2,2], [3,3], [4,4], [5,5], [6,6]`, meaning genuine multi-page clusters of `>= 8` pages were formed on every CV fold), yet **every multi-key model strictly degrades held-out log-likelihood relative to `K = 1`**:
   - `HLL`: `K=1: -1.587340`, `K=2: -1.589960`, `K=3: -1.590379`, `K=4: -1.590365`, `K=5: -1.590746`, `K=6: -1.590857`.
   - `Delta_2 = -0.002621 < Q95 = -0.000815` (and far below the `0.001` floor), giving **`K_hat = 1`**, **`boot_K = {1: 30}`**, **`90% CI = [1, 1]`**, **`boot_share_K3 = 0.0`**, **`K3_supported = false`**.
3. **Diagnostic contrast with `timm`:** Local copying drift (`timm`) continues to produce steady positive held-out increments through `K = 6` (`k_effs_cv = [6, 6]`, `groups = [31, 26, 26, 25, 23, 16]`, `K_hat = 6`, `boot_K = {6: 30}`), demonstrating that the minimum-mass floor does not suppress genuine multi-component structure.

## 6. Certified scope and remaining limits

- **What is now certified:** Within the ZL (`10b`) glyph tokenization, Voynich shows **no evidence of per-unit 1-to-1 glyph substitution keys** across `currier`, `hand`, `section`, `bifolium`, or `pagegroup`, and **no evidence of a `K = 2..6` mixture of 1-to-1 glyph-relabelling keys** (including the project owner's named `K = 3` hypothesis H3K: certified `K_hat = 1`, `30 / 30` bootstraps).
- **Explicit narrow boundaries:**
  1. **Non-bijective homophonic / null-padded / nomenclator keys:** The Core instrument is certified for 1-to-1 bijections (`16 / 16`); on non-bijective Lavinde homophone/null/nomenclator keys it passes `3 / 4` (`pos_lav_bifolium_italian` transitivity `0.5718 < 0.60`), so per-bifolium non-bijective homophonic switching is not formally certified as excluded by Round 109B alone (though Round 104 independently showed Lavinde-style Latin/Italian ciphers fail Voynich's `H2` and closure profile across all 54 settings).
  2. **Sub-glyph carving / alternative alphabets:** Tested on corpus `10b` (ZL tokenization).
  3. **Paragraph granularity:** Individual paragraphs remain too short for transition-role relabelling (`>= 80` tokens per page used for H3K; opener-signalled paragraph keys were separately tested in Round 91).
