# Round 107: positive Rank-2 simulator against Rank 1 and a hybrid (Gemini second look, test #5)

Preregistered in `scripts107/PREREG107_RANK2_SIMULATOR.md` and amended before any EVAL result in `scripts107/PREREG107_ADDENDUM_A.md`. Code: `scripts107/` (`lib107.py`, `1070_voynich_ref.py`, `1071_tune.py`, `1072_eval.py`, `1073_verdict.py`, `1074_build_clauses.py`). Data and results: `data107/culpeper_clauses.json`, `results107/` (`voynich_ref.json`, `ref_halves.jsonl`, `tune_R1.jsonl`, `tune_R2.jsonl`, `tune_R2cf.jsonl`, `tune_R3.jsonl`, `eval_runs.jsonl`, `verdict.json`, `tables.md`, `pareto.png`, plus pre-addendum archive `results107/preaddendum/`). CPU only, 2 workers max, `nice -n 10`.

No decipherment is attempted, no meanings are assigned to any word, and the source corpora (Culpeper, Pliny, Bede, Dante) are used purely as statistical vehicles.

## Verdicts

- **Primary verdict (original constraint-battery rule, 14 constraints, 26 metrics on EVAL):** **`inconclusive (instrument); descriptive: neither family meets all constraints as built; Rank 1 is closer, not sufficient`**.
  - **Instrument sanity gate failed:** `voynich_FIT`, scored against the `voynich_EVAL` target using `2 sd_half` tolerances from the 60 random equal-token page halves, meets only **3 of 14 constraints** (`C1`, `C5`, `C6`; **15 of 26 metrics** fitting; `D = 2.06`), well below the preregistered threshold of `>= 13 of 14`.
  - **Positive control passed:** **1.000** accuracy (**50/50** held-out seeds `107200-107209` across `R1`, `R2`, `R2cf`, `R3`, `N1`: `10/10` each, threshold `>= 0.80` overall and `>= 6/10` per family).
  - **Negative / control gates passed:** `latin_bede` meets **0/14** (`<= 11/14`), `italian_dante` meets **2/14** (`<= 11/14`), `encrypted_bede` meets **0/14** (`<= 11/14`), and `shuffled` misses both `C10` (`nwce_pp` z `+15.1`) and `R80/82` (`cpl` z `-10.5`).
  - **Descriptive family comparison (against EVAL):** Neither Rank 1 (`R1`, **4/14** constraints, **9/26** metrics, `D = 5.37`, 2,000-draw seed bootstrap 95% CI `[5.29, 5.47]`) nor Rank 2 (`R2`, **2/14** constraints, **7/26** metrics, `D = 6.39`, seed CI `[6.15, 6.47]`) meets all constraints. `R1` meets `>= 2` more constraints than `R2` (`4` vs `2`) and its seed-bootstrap `D` CI lies strictly below `R2`'s (`5.47 < 6.15`), giving the descriptive lean `"Rank 1 is closer, not sufficient"`. Chunk-free `R2cf` meets **3/14** constraints (**10/26** metrics, `D = 5.80`, seed CI `[5.69, 6.19]`); `R3` meets **0/14** (**6/26** metrics, `D = 7.19`, seed CI `[6.94, 7.27]`).
  - **Negative-baseline warning (battery weakness):** Round-104 cipher negative `N2` (`E_c10_len2`, `SPELL` and `SET` arms) meets **2/14** constraints (`D = 6.82` and `6.51`), tying `R2` (**2/14**) and exceeding `R3` (**0/14**). Both `N1` (`1/14`) and `N2` (`2/14`) exceed `R3` (`0/14`), while `R1` (`4/14`) and `R2cf` (`3/14`) exceed both negatives.
- **Gemini verdict line (Addendum A change 7: viability gate + comparative win rules):** **`tied / neither wins as built`**; **viable: `R1=False`, `R2=False`, `R2cf=False`, `R3=False`**; **winners: `[]`**.
  - **Viability gate** (every metric of core constraints `C1`, `C2`, `C3a`, `C5`, `C10` within `3 sd_half`, and no directional sign flip `later_rarer > 0.55`, `dir82 > 0.55`, or `rho_wrap > +0.15`): every simulator fails multiple core metrics (`R1` misses `h2`, `wl`, `ttr`, `nwce_pp`; `R2` misses `closure`, `F1`, `R_ls`, `bare_ratio`, `h2`, `wl`, `nwce_pp`; `R2cf` misses `F1`, `bare_ratio`, `h2`, `ttr`, `nwce_pp`; `R3` misses `closure`, `F1`, `bare_ratio`, `h2`, `wl`, `ttr`, `nwce_pp`; only `voynich_FIT` is viable on the core/flip gate).
  - **Comparative rule** (`>= 80%` paired-seed lower `D`, equal-or-smaller effective FIT parameter count, and non-overlapping 100-resample page-bootstrap `D` 95% CIs): `R1` achieves `100%` paired-seed lower `D` against `R2`, `R2cf`, and `R3`, and `R1` (`3,709`) has fewer effective FIT numbers than `R2` (`6,434`), **but** page-bootstrap 95% CIs overlap (`R1` `[5.97, 6.63]` vs `R2` `[6.57, 7.20]` and `R2cf` `[6.28, 7.13]`). Only `R1` vs `R3` has separated page CIs (`[5.97, 6.63]` vs `[7.07, 7.69]`), where `R1` has more effective parameters than `R3` (`3,709 > 3,108`).

## Data, split, sources, and statistical setup

- **Voynich corpus:** Corpus `10b` (`data10/corpora10b.json`), `voynich_running` (**35,070** running tokens across **207** paragraph-bearing pages; **39,018** tokens in `voynich_all` across **227** total pages, including **1,199** `LABEL` tokens on **57** label-bearing pages from `scripts78/lib78.layout_of`).
- **Stratified bifolium split (Addendum A change 3):** Each page is assigned a stratum `(section, Currier, hand)` by majority over `voynich_all` tokens and a bifolium via `lib78.bifolium_map`; within each stratum, bifolia in manuscript order alternate `FIT`, `EVAL`, `FIT`, ...:
  - **FIT half:** **132** total pages (**122** running-text pages, **10** non-paragraph-only pages), **20,289** running tokens, **768** label tokens across **36** label-bearing pages.
  - **EVAL half:** **95** total pages (**85** running-text pages, **10** non-paragraph-only pages), **14,781** running tokens, **431** label tokens across **21** label-bearing pages.
- **Spread (`sd_half`):** Standard deviation across the **60 halves** of **30 random equal-token page splits** of the full corpus (`lib104.half_ranks`, seeds `107001-107030`, labels following their pages).
- **Source corpora for Rank 2 / Rank 3:**
  - **Culpeper (`data107/culpeper_clauses.json`, `1074_build_clauses.py`):** **674** entries, **24,708** punctuation-bounded clauses, **117,993** words (median clause length **4** words; verified word-for-word identical to `data62/culpeper_tokens.json` once punctuation is stripped). Alternating by entry index: **FIT source** = **337** entries, **13,122** clauses, **61,939** words (median **125** words/entry, median **4** words/clause); **EVAL source** = **337** entries, **11,586** clauses, **56,054** words (median **123** words/entry, median **4** words/clause).
  - **Pliny sensitivity source (`Naturalis historia`, lines 38,000-51,500):** **FIT source** = **370** entries, **8,105** clauses, **40,310** words (median **82.5** words/entry, median **4** words/clause); **EVAL source** = **369** entries, **8,276** clauses, **41,974** words (median **86** words/entry, median **4** words/clause).
- **Shared edge calibrations (Voynich FIT only, fixed, not tuned):**
  - **E1:** `SPELL` (`980_lib.calibrate(..., PFX4)["spell_any"]` on FIT, **52** effective numbers) or `SET` (`set_scribe` with `set_V` of **444** types + `set_w` + `set_q`, **445** effective numbers).
  - **E2:** Section x Currier FIT line-final `m/g` shares (`mg_cov` across **12** cells, `mg_cov_all = 0.174005`, `p_m = 0.890511`, **14** effective numbers).
  - **E3:** FIT label `o`-initial share `lab_o = 0.522135` (**1** effective number).
- **Statistical intervals and hypothesis tests:** Per PREREG107 and Addendum A, metrics are evaluated by `|mean_30_seeds - Voynich_EVAL| <= 2 sd_half` (one-sided `>= Voynich_EVAL - 2 sd_half` for `D_lang`), alongside per-metric seed-fit shares across 30 seeds (`107100-107129`), 2,000-draw seed bootstrap 95% CIs of `D = sqrt(mean(min(|z|, 10)^2))`, and 100-draw page-bootstrap 95% CIs of `D` (on seed `107100`). No Holm p-values were preregistered or computed in Round 107.
- **Disclosed glue functions (`scripts107/lib107.py`):**
  1. **C9 (`label_metrics`):** `lab_o_ex` = mean over pages with both labels and running text of `(mean label lib78.f_o - mean running lib78.f_o)`; `lab_att` = share of label tokens whose exact type appears in running text on at least one *other* page of the same half.
  2. **R106 (`rho_wrap`):** `ln_len` = sum of unit lengths plus spaces (`len(line) - 1`); per-page capacity = 90th percentile of `ln_len`; consecutive same-paragraph lines without `pi` on pages with `>= 3` pairs give `(p90 - ln_len[i], len(first_word[i+1]))`, passed to `scripts106/1064_t4_wrap.rho_w`.
  3. **R79 (`d_lang`):** First `>= 11,000` running tokens profiled via `scripts79/791_profile.profile`, raw distances (`793_verdict.raw`) to the 17 languages in `results79/profile.json` divided by the median own-pair raw distance of the Voynich halves in `results79/profile.json`, taking the minimum.

## Why the split changed and why the sanity gate failed

Under the **original round-53 quire split** (`results107/preaddendum/voynich_ref.json`), Voynich FIT and EVAL differed sharply on section-sensitive metrics: `mg_cov` (`0.2100` vs `0.1385`, `z = +7.00`), `wl` (`4.3599` vs `4.1145`, `z = +6.96`), `R_ls` (`0.5035` vs `0.3852`, `z = +6.61`), `ttr` (`0.4559` vs `0.4071`, `z = +5.45`), `D_lang` (`25.6972` vs `21.4559`, `z = +4.92`), `phi_ex` (`0.1016` vs `0.0572`, `z = +4.07`), `lab_att` (`0.4688` vs `0.5936`, `z = -4.07`), `ch_sh` (`0.2245` vs `0.2699`, `z = -3.57`), `cpl` (`1.1597` vs `1.2132`, `z = -3.10`), and `closure` (`0.3744` vs `0.4597`, `z = -2.80`).

Addendum A replaced the quire split with the section/Currier/hand-stratified alternating bifolium split and added the **sanity gate** (`voynich_FIT` must meet `>= 13/14` constraints against `voynich_EVAL`). That gate **failed** (`voynich_FIT` meets only **3/14** constraints, **15/26** metrics, `D = 2.06`), for two structural reasons visible in `results107/voynich_ref.json`:
1. Alternating bifolia from index 0 (`FIT, EVAL, ...`) inside each `(section, Currier, hand)` stratum gave FIT **132 pages (20,289 running tokens, 768 labels)** vs EVAL **95 pages (14,781 running tokens, 431 labels)** — an unequal split, whereas `sd_half` measures spread over equal-token random page halves (~17,535 running tokens each). Type-attestation (`lab_att`, FIT `0.5807` vs EVAL `0.4524`, `z = +4.19`) and lexical-vocabulary metrics (`D_lang`, `21.7614` vs `24.6168`, `z = -3.31`) shift strongly with half size and page count.
2. Even with balanced sections, adjacent pages within a bifolium correlate more weakly across bifolia on fine-grained metrics (`rho_wrap` FIT `+0.0042` vs EVAL `-0.0860`, `z = +3.75`; `phi_ex` `0.0930` vs `0.0613`, `z = +2.91`; `sp_ed1_lex1` `-0.1012` vs `+0.0210`, `z = -2.88`; `cpl` `1.1649` vs `1.2142`, `z = -2.86`; `wo_res1` `0.0251` vs `0.0168`, `z = +2.79`; `mg_excl` `0.6816` vs `0.7470`, `z = -2.47`; `nwce_pp` `0.9733` vs `0.9768`, `z = -2.28`; `bare_ratio` `0.2834` vs `0.3890`, `z = -2.21`; `F1` `0.8524` vs `0.8591`, `z = -2.12`).

Consequently, per Addendum A change 3, the primary verdict is **`inconclusive (instrument)`** and all simulator comparisons are **descriptive**.

## Constraints met across all models, arms, and controls (EVAL, 2 sd_half)

| constraint | R1 | R2 | R2cf | R3 | N1 | N2 | N1_SET | N2_SET | R1_alt | R2_alt | R2cf_alt | R3_alt | R1d | R2w | R2_pliny | R2cf_pliny | R3_pliny | latin_bede | italian_dante | encrypted_bede | timm | shuffled | voynich_FIT |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | miss | miss | met | miss | miss | miss | miss | miss | miss | miss | miss | miss | met | miss | miss | miss | miss | miss | miss | miss | miss | miss | met |
| C2 | met | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | met | miss | miss | miss | miss | miss | miss | miss | miss | met | miss |
| C3a | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | met | miss | miss | miss | miss | miss | miss |
| C4 | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss |
| C5 | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | met |
| C6 | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | met | met |
| C7 | met | met | met | miss | miss | miss | miss | miss | miss | met | met | miss | met | met | met | miss | miss | miss | met | miss | met | met | miss |
| C9 | met | met | miss | miss | miss | miss | miss | miss | met | met | miss | miss | met | met | miss | miss | miss | miss | miss | miss | miss | met | miss |
| C10 | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | met | miss | miss | miss | miss | miss | miss | miss | miss |
| C10+ | miss | miss | miss | miss | met | met | met | met | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss |
| R80/82 | miss | miss | met | miss | miss | met | miss | met | miss | miss | miss | miss | miss | met | met | miss | miss | miss | met | miss | miss | miss | miss |
| SPEC | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss |
| R98 | miss | miss | miss | miss | miss | miss | miss | miss | met | miss | miss | miss | miss | miss | miss | miss | met | miss | miss | miss | miss | miss | miss |
| R106 | met | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | miss | met | miss | miss |
| **met (of 14)** | **4** | **2** | **3** | **0** | **1** | **2** | **1** | **2** | **2** | **2** | **1** | **0** | **4** | **3** | **3** | **0** | **2** | **0** | **2** | **0** | **2** | **4** | **3** |
| metrics fit (of 26) | 9 | 7 | 10 | 6 | 7 | 8 | 7 | 10 | 7 | 6 | 7 | 6 | 8 | 8 | 8 | 8 | 8 | 1 | 7 | 1 | 3 | 12 | 15 |
| D | 5.37 | 6.39 | 5.80 | 7.19 | 6.82 | 6.82 | 6.62 | 6.51 | 5.97 | 6.68 | 5.93 | 6.49 | 5.74 | 6.47 | 6.28 | 6.67 | 6.19 | 8.18 | 7.62 | 8.39 | 8.57 | 5.58 | 2.06 |
| D 95% seed CI | 5.29-5.47 | 6.15-6.47 | 5.69-6.19 | 6.94-7.27 | 6.72-6.88 | 6.57-6.96 | 6.43-6.73 | 6.47-6.85 | 5.83-6.15 | 6.54-6.78 | 5.86-6.05 | 6.41-6.61 | 5.69-5.82 | 6.41-6.55 | 6.15-6.61 | 6.65-7.06 | 6.13-6.30 | — | — | — | — | 5.55-5.61 | — |
| viable (Gemini) | False | False | False | False | False | False | False | False | False | False | False | False | False | False | False | False | False | False | False | False | False | False | True |

Notes on controls and extra arms:
- `R1_alt` (`SET`, `D = 5.97`), `R2_alt` (`SET`, `D = 6.68`), `R2cf_alt` (`SPELL`, `D = 5.93`), and `R3_alt` (`SPELL`, `D = 6.49`) all perform worse or tie on constraints met compared to their primary tuned arms (`2, 2, 1, 0` vs `4, 2, 3, 0`).
- **Directed coupling arm `R1d` (`4/14`, `D = 5.74`):** Unlike undirected `R1`, `R1d` passes `C1` (`closure = 0.435`), **fails the directional sign-flip gate on both `later_rarer` (`0.565`, `> 0.55`) and `dir82` (`0.728`, `> 0.55`)**, and worsens `cpl` (`3.550` vs `3.202`). Undirected coupling in `R1` removes the `later_rarer` (`0.475`) and `dir82` (`0.530`) sign flips.
- **Word-level laying arm `R2w` (`3/14`, `D = 6.47`):** Slightly higher `D` than clause-bounded `R2` (`6.39`), with severe bare-stem excess (`bare_ratio = 1.916` vs `0.950`) and worse `closure` (`0.702` vs `0.630`).
- **Pliny Latin sensitivity (10 seeds each at Culpeper-tuned settings):** `R2_pliny` meets **3/14** (`D = 6.28`, `C7`, `C10`, `R80/82`), `R2cf_pliny` meets **0/14** (`D = 6.67`), and `R3_pliny` meets **2/14** (`D = 6.19`, `C3a`, `R98`). None reaches `R1`'s `D` or constraint count.
- **`latin_bede` vs `encrypted_bede`:** Identical on every symbol-invariant metric (`closure 1.130253`, `F1 0.241706`, `bare_ratio 6.356338`, `h2 3.470922`, `wl 6.140045`, `ttr 0.593643`, `dir82 0.452055`, `D_lang 0.000000`, `nwce_pp 0.953606`, `cpl 1.329466`, `sp_ed1_lex1 -0.213359`, `sp_lex_tail 0.196086`, `sp_ed1_tail 0.041805`, `pd_ed1_across 1.002004`, `rho_wrap -0.003767`), differing only on glyph-identity rules (`mg_cov`, `mg_excl`, `R_ls`, `phi_ex`, `wo_res1`, `wo_res2` which condition on `'m'/'g'`, `'s'/'d'/'t'/'y'`, and edge units).

## Complete metric battery on EVAL (26 metrics + `nwce` reported)

Values are 30-seed means (with `z` against `sd_half`; `x` marks `|z| > 2`, or `z < -2` for one-sided `D_lang`).

| metric | constraint | Voynich EVAL | sd_half | Voynich FIT (z) | R1 | R2 | R2cf | R3 | N1 | N2 |
|---|---|---|---|---|---|---|---|---|---|---|
| closure | C1 | 0.442 | 0.030 | 0.406 (-1.2) | 0.516 (+2.5) x | 0.630 (+6.2) x | 0.403 (-1.3) | 0.547 (+3.5) x | 1.090 (+21.3) x | 1.019 (+18.9) x |
| F1 | C2 | 0.859 | 0.003 | 0.852 (-2.1) x | 0.863 (+1.3) | 0.536 (-101.3) x | 0.445 (-130.1) x | 0.784 (-23.4) x | 0.248 (-191.7) x | 0.197 (-207.7) x |
| R_ls | C3a | 0.435 | 0.018 | 0.459 (+1.3) | 0.384 (-2.8) x | 0.378 (-3.2) x | 0.432 (-0.2) | 0.434 (-0.1) | 0.373 (-3.5) x | 0.368 (-3.8) x |
| bare_ratio | C3a | 0.389 | 0.048 | 0.283 (-2.2) x | 0.347 (-0.9) | 0.950 (+11.8) x | 0.575 (+3.9) x | 0.966 (+12.1) x | 3.961 (+74.9) x | 4.064 (+77.0) x |
| mg_cov | C4 | 0.180 | 0.010 | 0.174 (-0.6) | 0.173 (-0.7) | 0.172 (-0.8) | 0.171 (-0.8) | 0.173 (-0.7) | 0.172 (-0.8) | 0.172 (-0.7) |
| mg_excl | C4 | 0.747 | 0.026 | 0.682 (-2.5) x | 0.466 (-10.6) x | 0.394 (-13.3) x | 0.527 (-8.3) x | 0.303 (-16.8) x | 0.963 (+8.2) x | 0.841 (+3.5) x |
| h2 | C5 | 2.599 | 0.022 | 2.602 (+0.1) | 3.299 (+32.4) x | 3.791 (+55.2) x | 3.703 (+51.1) x | 3.272 (+31.2) x | 3.617 (+47.1) x | 3.540 (+43.6) x |
| wl | C5 | 4.277 | 0.035 | 4.235 (-1.2) | 4.152 (-3.6) x | 4.057 (-6.2) x | 4.283 (+0.2) | 3.797 (-13.6) x | 6.143 (+52.9) x | 6.093 (+51.5) x |
| ttr | C5 | 0.445 | 0.009 | 0.438 (-0.8) | 0.391 (-6.1) x | 0.423 (-2.4) x | 0.418 (-3.0) x | 0.301 (-16.1) x | 0.664 (+24.5) x | 0.613 (+18.8) x |
| qo_o | C6 | 0.528 | 0.019 | 0.508 (-1.1) | 0.416 (-6.0) x | 0.118 (-22.0) x | 0.050 (-25.7) x | 0.318 (-11.3) x | 0.006 (-28.1) x | 0.002 (-28.3) x |
| ch_sh | C6 | 0.238 | 0.013 | 0.234 (-0.3) | 0.195 (-3.4) x | 0.040 (-15.6) x | 0.026 (-16.7) x | 0.196 (-3.3) x | 0.003 (-18.5) x | 0.000 (-18.7) x |
| later_rarer | C6 | 0.480 | 0.016 | 0.466 (-0.9) | 0.475 (-0.3) | 0.467 (-0.8) | 0.526 (+2.7) x | 0.475 (-0.3) | 0.696 (+13.1) x | 0.336 (-8.8) x |
| dir82 | C6 | 0.490 | 0.009 | 0.499 (+1.1) | 0.530 (+4.6) x | 0.508 (+2.1) x | 0.500 (+1.2) | 0.499 (+1.1) | 0.505 (+1.8) | 0.511 (+2.5) x |
| D_lang | C7 | 24.617 | 0.863 | 21.761 (-3.3) x | 23.846 (-0.9) | 38.084 (0.0) | 23.416 (-1.4) | 17.070 (-8.7) x | 4.902 (-22.9) x | 4.184 (-23.7) x |
| lab_o_ex | C9 | 0.287 | 0.052 | 0.338 (+1.0) | 0.332 (+0.9) | 0.346 (+1.2) | 0.415 (+2.5) x | 0.376 (+1.7) | 0.433 (+2.8) x | 0.453 (+3.2) x |
| lab_att | C9 | 0.452 | 0.031 | 0.581 (+4.2) x | 0.483 (+1.0) | 0.416 (-1.2) | 0.450 (-0.1) | 0.690 (+7.8) x | 0.387 (-2.1) x | 0.440 (-0.4) |
| nwce_pp | C10 | 0.977 | 0.002 | 0.973 (-2.3) x | 0.952 (-16.1) x | 0.778 (-129.5) x | 0.696 (-182.8) x | 0.718 (-168.4) x | 0.967 (-6.1) x | 0.953 (-15.5) x |
| wo_res1 | C10+ | 0.017 | 0.003 | 0.025 (+2.8) x | 0.025 (+2.7) x | 0.401 (+129.6) x | 0.384 (+124.1) x | 0.535 (+175.0) x | 0.021 (+1.2) | 0.017 (+0.2) |
| wo_res2 | C10+ | 0.006 | 0.003 | 0.004 (-0.8) | 0.018 (+4.0) x | 0.278 (+95.6) x | 0.285 (+97.8) x | 0.391 (+135.2) x | 0.003 (-0.9) | 0.003 (-1.0) |
| cpl | R80/82 | 1.214 | 0.017 | 1.165 (-2.9) x | 3.202 (+115.2) x | 1.128 (-5.0) x | 1.240 (+1.5) | 1.146 (-3.9) x | 1.269 (+3.2) x | 1.211 (-0.2) |
| sp_ed1_lex1 | SPEC | 0.021 | 0.042 | -0.101 (-2.9) x | -0.291 (-7.3) x | -0.101 (-2.9) x | 0.162 (+3.3) x | -0.227 (-5.8) x | -0.141 (-3.8) x | -0.250 (-6.4) x |
| sp_lex_tail | SPEC | -0.176 | 0.048 | -0.104 (+1.5) | -0.183 (-0.2) | -0.067 (+2.3) x | -0.076 (+2.1) x | -0.079 (+2.0) x | -0.094 (+1.7) | -0.092 (+1.8) |
| sp_ed1_tail | SPEC | -0.120 | 0.057 | -0.043 (+1.4) | -0.256 (-2.4) x | -0.056 (+1.1) | -0.073 (+0.8) | -0.046 (+1.3) | -0.054 (+1.2) | -0.044 (+1.3) |
| pd_ed1_across | SPEC | 1.200 | 0.073 | 1.210 (+0.1) | 3.540 (+32.2) x | 1.166 (-0.5) | 1.310 (+1.5) | 1.046 (-2.1) x | 1.249 (+0.7) | 1.149 (-0.7) |
| phi_ex | R98 | 0.061 | 0.011 | 0.093 (+2.9) x | 0.007 (-5.0) x | 0.091 (+2.7) x | 0.119 (+5.3) x | 0.185 (+11.3) x | 0.002 (-5.4) x | 0.007 (-5.0) x |
| rho_wrap | R106 | -0.086 | 0.024 | 0.004 (+3.8) x | -0.048 (+1.6) | 0.003 (+3.7) x | -0.003 (+3.5) x | 0.018 (+4.3) x | 0.005 (+3.8) x | 0.004 (+3.7) x |
| nwce (rep.) | C10 orig | 0.977 | — | 0.974 | 0.953 | 0.777 | 0.695 | 0.717 | 0.968 | 0.954 |

- **Nearest language (`D_lang`):** Voynich EVAL (`24.617`) and Voynich FIT (`21.761`) both have `viet_tone` as nearest language. `R1` (`30/30`), `R1d` (`30/30`), and `shuffled` (`30/30`) also map to `viet_tone` (`R3` maps `20/30` to `viet_tone`, `7` `ewe`, `3` `yoruba_tone`). `R2` maps `21/30` to `yoruba_tone` and `9` to `pinyin_classical_num` (`R2cf`: `16` `yoruba_tone`, `14` `ewe`). All `N1`/`N2` (`SPELL` and `SET`) map to `latin_bede` (`29-30/30`, `1` `turkish`), with `D_lang` `3.51-4.93` (far inside the plain-language band). `latin_bede` and `encrypted_bede` score `D_lang = 0.000` (`latin_bede`, which is in `results79/profile.json`); `italian_dante` (not in `results79`'s 17-language set) scores `32.771` (`yoruba_tone`); `timm` scores `36.413` (`latin_bede`).
- **Per-seed fit shares** (fraction of 30 seeds within `2 sd_half`): in `results107/tables.md`, `mg_cov` fits `0.90-0.97` across all families by construction (E2), whereas `h2` (`0.00` for every family), `nwce_pp` (`0.00` for every family), `mg_excl` (`0.00-0.13`), and `qo_o` (`0.00-0.03`) almost never fit on any single seed.

## Tuned settings, E1 arms, and effective fitted parameters

| family | tuned setting (64 FIT candidates) | FIT D | other-arm best | other-arm FIT D | effective Voynich-FIT numbers | EVAL D (seed CI) | page-boot D 95% |
|---|---|---|---|---|---|---|---|
| `R1` | `R=124.871, alpha=1.047, lam=2.308, c=0.500, e1=SPELL` | `5.30` | `R=28.192, alpha=1.122, lam=1.463, c=0.491, e1=SET` | `5.59` | **3,709** (`slot_pools 2089, junction_T 1505, junction_P 43`, shared `E1_SPELL 52, E2 14, E3 1`, knobs `5`) | `5.37` (`5.29-5.47`) | `5.97-6.63` (med `6.28`) |
| `R2` | `m=2.072, pi=0.567, v=0.543, kappa=0.833, e1=SPELL` | `5.98` | `m=2.308, pi=0.837, v=0.362, kappa=0.818, e1=SET` | `6.10` | **6,434** (`chunk_pools 6268, pre_pool 34, edit_tables 60`, shared `E1_SPELL 52, E2 14, E3 1`, knobs `5`) | `6.39` (`6.15-6.47`) | `6.57-7.20` (med `6.92`) |
| `R2cf` | `m=2.475, pi=0.625, v=0.600, kappa=0.249, e1=SET` | `6.00` | `m=2.640, pi=0.441, v=0.536, kappa=1.000, e1=SPELL` | `6.04` | **596** (`unit_marginals 131`, shared `E1_SET 445, E2 14, E3 1`, knobs `5`) | `5.80` (`5.69-6.19`) | `6.28-7.13` (med `6.67`) |
| `R3` | `cov=0.702, trunc=1.000, v=0.496, kappa=0.656, e1=SET` | `6.32` | `cov=0.800, trunc=1.994, v=0.600, kappa=1.000, e1=SPELL` | `6.37` | **3,108** (`slot_pools 2089, chunk_pools_1_2 494, edit_tables 60`, shared `E1_SET 445, E2 14, E3 1`, knobs `5`) | `7.19` (`6.94-7.27`) | `7.07-7.69` (med `7.35`) |

Pareto figure (EVAL `D` vs log effective Voynich-FIT-derived numbers): `results107/pareto.png`. Note that `R2cf` achieves lower EVAL `D` (`5.80`) with **596** effective Voynich-FIT numbers than `R2` (`6.39` with **6,434** numbers) or `R3` (`7.19` with **3,108** numbers), while `R1` achieves the lowest `D` (`5.37`) at **3,709** effective numbers.

## Chunk contribution (`R2` minus `R2cf`, Addendum A change 1)

Comparing `R2` (chunk pools + `sim37.edit`) against chunk-free `R2cf` (position-marginal unit unigrams + single-unit substitution, no `pre` one-syllable prefix):

- Borrowing Voynich chunks helps `F1` (`0.536` vs `0.445`, `|z|` `101.27` vs `130.09`), `qo_o` (`0.118` vs `0.050`, `|z|` `22.03` vs `25.69`), `ch_sh` (`0.040` vs `0.026`, `|z|` `15.62` vs `16.73`), `nwce_pp` (`0.778` vs `0.696`, `|z|` `129.46` vs `182.76`), `later_rarer` (`0.467` vs `0.526`, `|z|` `0.81` vs `2.75`), `lab_o_ex` (`0.346` vs `0.415`, `|z|` `1.15` vs `2.49`), and `phi_ex` (`0.091` vs `0.119`, `|z|` `2.73` vs `5.30`).
- However, `R2cf` beats `R2` overall (`D = 5.80` vs `6.39`, `3/14` vs `2/14` constraints, `10/26` vs `7/26` metrics) because `R2` suffers worse misses on `closure` (`0.630` vs `0.403`, `|z|` `6.18` vs `1.28`), `bare_ratio` (`0.950` vs `0.575`, `|z|` `11.77` vs `3.91`), `R_ls` (`0.378` vs `0.432`, `|z|` `3.20` vs `0.18`), `wl` (`4.057` vs `4.283`, `|z|` `6.24` vs `0.17`), `mg_excl` (`0.394` vs `0.527`, `|z|` `13.34` vs `8.31`), `h2` (`3.791` vs `3.703`, `|z|` `55.16` vs `51.08`), and `cpl` (`1.128` vs `1.240`, `|z|` `5.00` vs `1.48`). Note also that `R2` tuned to `e1=SPELL` while `R2cf` tuned to `e1=SET` (`R2cf_alt` with `SPELL` has `D = 5.93`, `1/14` constraints).

## Gemini comparative rule (all 12 pairs, Addendum A change 7)

| pair | share lower D (30 paired seeds) | budget ok (eff. params `<=`) | page CIs separated | wins |
|---|---|---|---|---|
| `R1 > R2` | `1.00` | `True` (`3709 <= 6434`) | `False` | `False` |
| `R1 > R2cf` | `1.00` | `False` (`3709 > 596`) | `False` | `False` |
| `R1 > R3` | `1.00` | `False` (`3709 > 3108`) | `True` | `False` |
| `R2 > R1` | `0.00` | `False` | `False` | `False` |
| `R2 > R2cf` | `0.30` | `False` | `False` | `False` |
| `R2 > R3` | `0.93` | `False` | `False` | `False` |
| `R2cf > R1` | `0.00` | `True` | `False` | `False` |
| `R2cf > R2` | `0.70` | `True` | `False` | `False` |
| `R2cf > R3` | `1.00` | `True` | `False` | `False` |
| `R3 > R1` | `0.00` | `True` | `False` | `False` |
| `R3 > R2` | `0.07` | `True` | `False` | `False` |
| `R3 > R2cf` | `0.00` | `False` | `False` | `False` |

## What separates the families and predictions that split Rank 1 and Rank 2

Constraints met by at least one main family and missed by another:
- **`C1` (`closure`):** met by `R2cf` (`0.403`, `z = -1.3`) and `R1d`; missed by `R1` (`+2.5`), `R2` (`+6.2`), `R3` (`+3.5`).
- **`C2` (`F1`):** met by `R1` (`0.863`, `z = +1.3`); severely missed by `R2` (`0.536`, `z = -101.3`), `R2cf` (`0.445`, `z = -130.1`), and `R3` (`0.784`, `z = -23.4`).
- **`C7` (`D_lang`):** met by `R1` (`23.846`), `R2` (`38.084`), `R2cf` (`23.416`); missed by `R3` (`17.070`, `z = -8.7`).
- **`C9` (`lab_o_ex`, `lab_att`):** met by `R1` and `R2`; missed by `R2cf` (`lab_o_ex` `z = +2.5`) and `R3` (`lab_att` `z = +7.8`).
- **`R80/82` (`cpl`):** met by `R2cf` (`1.240`, `z = +1.5`); missed by `R1` (`3.202`, `z = +115.2`, massive over-coupling from `c = 0.5`), `R2` (`1.128`, `z = -5.0`), and `R3` (`1.146`, `z = -3.9`).
- **`R106` (`rho_wrap`):** met by `R1` (`-0.048`, `z = +1.6`); missed by `R2`, `R2cf`, and `R3` (`z = +3.5` to `+4.3`).

**Thirteen metrics split `R1` and `R2` by more than `4 sd_half`:**

| metric | Voynich EVAL | R1 mean (z, fits?) | R2 mean (z, fits?) | (R1 - R2) / sd_half | where Voynich lies |
|---|---|---|---|---|---|
| `F1` | `0.8591` | `0.8633` (`+1.31`, yes) | `0.5364` (`-101.27`, no) | `+102.58` | between, fits R1 |
| `bare_ratio` | `0.3890` | `0.3465` (`-0.89`, yes) | `0.9503` (`+11.77`, no) | `-12.66` | between, fits R1 |
| `h2` | `2.5992` | `3.2986` (`+32.37`, no) | `3.7909` (`+55.16`, no) | `-22.79` | outside both, closer to R1 |
| `qo_o` | `0.5280` | `0.4162` (`-6.00`, no) | `0.1178` (`-22.03`, no) | `+16.03` | outside both, closer to R1 |
| `ch_sh` | `0.2384` | `0.1954` (`-3.39`, no) | `0.0399` (`-15.62`, no) | `+12.23` | outside both, closer to R1 |
| `D_lang` | `24.6168` | `23.8456` (`-0.89`, yes) | `38.0838` (`+0.00`, yes) | `-16.51` | between, fits both |
| `nwce_pp` | `0.9768` | `0.9520` (`-16.14`, no) | `0.7781` (`-129.46`, no) | `+113.33` | outside both, closer to R1 |
| `wo_res1` | `0.0168` | `0.0249` (`+2.71`, no) | `0.4006` (`+129.61`, no) | `-126.90` | outside both, closer to R1 |
| `wo_res2` | `0.0061` | `0.0175` (`+4.00`, no) | `0.2785` (`+95.59`, no) | `-91.59` | outside both, closer to R1 |
| `cpl` | `1.2142` | `3.2016` (`+115.15`, no) | `1.1279` (`-5.00`, no) | `+120.15` | between, closer to R2 |
| `sp_ed1_lex1` | `0.0210` | `-0.2907` (`-7.34`, no) | `-0.1007` (`-2.87`, no) | `-4.47` | outside both, closer to R2 |
| `pd_ed1_across` | `1.2003` | `3.5396` (`+32.16`, no) | `1.1658` (`-0.48`, yes) | `+32.64` | between, fits R2 |
| `phi_ex` | `0.0613` | `0.0070` (`-4.98`, no) | `0.0911` (`+2.73`, no) | `-7.71` | between, closer to R2 |

**Proposals for subsequent tests (not verdicts):**
- **Natural-language word-order signature (`C10` / `C10+`):** Every natural-entry encoding (`R2`, `R2cf`, `R3`, including `R2w` and Pliny arms) inherits strong multi-word collocation structure (`nwce_pp` `0.696-0.778` on Culpeper vs Voynich `0.977`; `wo_res1` `0.384-0.535` vs Voynich `0.017`; `wo_res2` `0.278-0.391` vs Voynich `0.006`). Under a fixed codebook, `C10+` separates natural-text encodings from Voynich by ~100+ `sd_half`. A Rank-2 mechanism that avoids this would need either much stronger context-dependent homophony/nulling or non-collocational tables (moving toward `R1` or `N1`/`N2`).
- **Character predictability (`C2` `F1`, `C5` `h2`):** All four simulators fail `h2` (`3.27-3.79` vs Voynich `2.60`, `z = +31` to `+55`), because even `R1`'s slot draws (`pre + core + suf`) and `R2`'s chunk draws (`syllable -> chunk`) do not enforce Voynich's cross-boundary glyph transition constraints (`R2`'s concatenated syllable chunks collapse `F1` to `0.536`).
- **Cross-line ED1 coupling vs paragraph breaks (`R80/82`, `SPEC`):** `R1` tuned `c = 0.50` to try to hit other metrics and massively overshot `cpl` (`3.202`) and `pd_ed1_across` (`3.540`), whereas `R2` under-coupled (`cpl = 1.128`) and `R1` cannot reproduce `sp_ed1_lex1` (`-0.291` vs `+0.021`). A Rank-1 generator with independent control over ED1 vs LEX lag-1 excess and modest `c` (and a Rank-2 generator tested with higher homophony or non-persistent cross-line reuse) remains untested.

## Post-hoc descriptive arm (not preregistered)

In `scripts107/1073_verdict.py` / `results107/tables.md`, widening the per-metric tolerance post-hoc to `max(2 sd_half, |Voynich_FIT - Voynich_EVAL|)` forces `voynich_FIT` to `14/14` (`26/26` metrics) by construction, and yields: `R1` **4/14** (`10` metrics), `R2` **4/14** (`10` metrics), `R2cf` **4/14** (`11` metrics), `R3` **0/14** (`6` metrics), `N1` **1/14** (`8` metrics), `N2` **3/14** (`9` metrics), `R1d` **5/14** (`9` metrics), `R2_pliny` **5/14** (`10` metrics), `shuffled` **5/14** (`13` metrics), `latin_bede` **1/14** (`2`), `italian_dante` **3/14** (`8`), `encrypted_bede` **1/14** (`2`), `timm` **2/14** (`3`). This arm is purely descriptive and was not preregistered.

## Deviations

1. **Pre-addendum archive:** Partial tuning under the original quire split (15 `R1` and 14 `R2` candidates on FIT) was stopped and archived in `results107/preaddendum/` after Addendum A replaced the split and added `R2cf`, `C10+`, `SPEC`, `dir82`, and clause-bounded laying.
2. **Metric count wording in Addendum A:** `PREREG107_ADDENDUM_A.md` writes `"14 constraints, 25 metrics"` in its heading while enumerating **26** metrics (`19` original + `dir82` + `wo_res1`, `wo_res2` + `sp_ed1_lex1`, `sp_lex_tail`, `sp_ed1_tail`, `pd_ed1_across`), and `scripts107/1073_verdict.py` computes `26` metrics in `verdict.json` and the main table (`metrics fitting (of 26)`) while its post-hoc header line still prints `(of 25)`. All numbers in this report use the exact 26 metrics evaluated in `verdict.json`.
3. **Symlinked gitignored inputs in execution tree:** Running `1073_verdict.py` required `data10/corpora10b.json` (built via `scripts10/01_build_corpora10.py` and `02_build_corpora10b.py`) and `ledger/sources/voynich_nu_transliterations/ZL3b-n.txt` (linked from the local gitignored source store).

## Limits

- One transcription (`ZL`, corpus `10b`); one primary source (`Culpeper`, English with Latin titles and apothecary unit signs) and one sensitivity source (`Pliny`, Latin); 64 tuning candidates per family.
- The sanity gate failed (`voynich_FIT` meets only 3/14 constraints against `voynich_EVAL` at `2 sd_half`), primarily because the alternating bifolium split yielded unequal halves (`20,289` vs `14,781` running tokens; `132` vs `95` total pages) while `sd_half` is measured on equal-token random page splits, and because bifolium-level heterogeneity exceeds equal-token random-split variance on `lab_att`, `rho_wrap`, `D_lang`, `phi_ex`, `sp_ed1_lex1`, and `cpl`.
- Shared edge rules (`E1`, `E2`, `E3`) achieve `C4` `mg_cov` and `C9` `lab_o_ex` largely by construction across models, yet fail `C4` `mg_excl` (`0.303-0.527` vs `0.747`) because `E2` modifies only line-final tokens without suppressing interior `m/g`.
- Several metrics are not independent (all run on the same token stream), and `N2` ties `R2` (`2/14` constraints) while exceeding `R3` (`0/14`), demonstrating that constraint counts alone at `2 sd_half` cannot certify weak positives without the negative baseline and `D`.
