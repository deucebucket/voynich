> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 123: `daiin` as a Terminator with a Line-Position-Preserving Null and Comparator Words

- **Issue**: `source issue #377` (Review 3, Proposal 8; complements Round 94 Part 3)
- **Date**: 2026-11-24
- **Scope**: Purely structural and statistical measurement. **No decipherment claims and no assigned meanings.** No word (`daiin`, `odaiin`, or any comparator) is translated or assigned a lexical meaning.
- **Blind rule**: All synthetic positive and negative controls (`scripts123/1231_controls_pilot.py`) are executed and audited BEFORE computing any real Voynich numbers (`scripts123/1232_run_voynich.py`).

## 1. Motivation (from Review 3 & Round 94)

the project owner's structural hypothesis (verbatim): [project hypothesis, see Research Questions in the ledger]

Review 3 (`review/REVIEW_80_94.md` §5, issue `#377`) identified two design flaws in Round 94 Part 3:
1. **Line-edge confound in `E2`**: Round 94 tested the gap CV of `daiin` against a within-page token shuffle. Because `daiin` prefers line edges (`~19.7%` line-initial, `~15.9%` line-final), its gaps naturally concentrate near multiples of line length; a plain within-page shuffle destroys that edge preference and can therefore make a non-terminator appear artificially regular (or distort its null).
2. **Line-start assumption in `E1`**: Round 94 scored the word after mid-line `daiin` for line-start-likeness (`LS`) and paragraph-start-likeness (`PS`). That only tests the terminator hypothesis if line starts are sentence starts. Furthermore, Round 94 used the 10b tokenization where `dch`, `tch`, `sch` remain merged single first units rather than split into front units `d`/`t`/`s` + `ch`.

## 2. Corpus, Tokenization, and Positional Classes

- **Corpus**: `voynich_running` version `10b` (`35,070` tokens, `740` paragraphs with `pi=True`, `206` folios, same skeleton as Round 94 via `sim37.skeleton()`).
- **Mandatory `dch`/`tch`/`sch` split**: Before computing ANY first-unit statistic, every token's first unit `u[0]` is split if it is `dch`, `tch`, or `sch`:
  - `dch -> d` (+ `ch` ...)
  - `tch -> t` (+ `ch` ...)
  - `sch -> s` (+ `ch` ...)
  All other units retain their `10b` segmentation. (A secondary sensitivity check also reports results without the split and with `pch/kch/fch` split, clearly marked secondary.)
- **Exact line-position classes**: Every token is assigned its exact positional signature `(is_op, is_pf, is_li, is_lf)` where `is_op` = paragraph-first (`pi`), `is_pf` = paragraph-last, `is_li` = line-first (`li`), `is_lf` = line-last (`lf`). For typical multi-word lines and paragraphs this yields the 5 mutually exclusive classes `OP`, `PF`, `LI`, `LF`, `MID` (plus exact compound classes such as `OP_PF` or `LI_LF` for 1-word lines/paragraphs, so no position class is ever corrupted by permutation).

## 3. Preregistered Tests

### Test T1 — Line-Position-Preserving Gap Dispersion (`T1_gap_posnull`)
- **Statistic**: Collect all within-paragraph token gaps `g = pos[k+1] - pos[k] - 1` between consecutive occurrences of target word `w` inside the same paragraph. Compute gap coefficient of variation `CV = sd(g) / mean(g)` (lower = more regular / terminator-like). Secondary diagnostics: Fano factor `var(g)/mean(g)` and `share_gap0 = P(g == 0)` (direct `w w` adjacency).
- **Null**: `R = 1,999` permutations of token identities **within `(page, pos_class)`**. This holds fixed every page's exact count of `w` in `OP`, `PF`, `LI`, `LF`, and `MID`, preserving any line-edge preference while breaking true sequential spacing.
- **Outputs**: `cv_obs`, `cv_null_mean`, `cv_null_sd`, `z_gap = (cv_obs - cv_null_mean) / cv_null_sd`, `ratio_gap = cv_obs / cv_null_mean`, and lower-tail `p_gap = (1 + #{null <= obs}) / (R + 1)`.
- **Diagnostic comparison**: Also compute the old Round 94 naive within-page shuffle (`naive_E2`) on every control and on Voynich solely to verify that `NC-EDGE-STRONG` triggers `naive_E2` while staying null under `T1_gap_posnull`.

### Test T2 — Comparator-Rank Gap Dispersion (`T2_gap_rank`)
- **Comparators (`C30`)**: The **30 word types nearest to `target` in mid-line (`MID`) token count**, excluding the paragraph-end target (`odaiin` / `PAR`) and `target` itself.
- **Statistic**: Compute `T1_gap_posnull` (`z_gap`, `ratio_gap`, `cv_obs`, `p_gap`) for `target` and all 30 types in `C30`.
- **Primary rank metric**: Rank of `target` among all `31` types (`{target} U C30`) ordered from lowest (most regular) to highest `z_gap` (1 = most regular). Also report ranks on raw `cv_obs` and `ratio_gap`.
- **Criterion**: Lowest 10% of comparators = `rank <= 3` out of `31` (`<= 9.7%`), combined with `p_gap < 0.05`.

### Test T3 — Whole First-Unit Distribution of Mid-Line After-Words (`T3a`, `T3b`, no line-start score)
- For every mid-line (`MID`) occurrence of a word `w` that is followed by a next word on the **same line** (`T[i+1]["ln"] == T[i]["ln"]`), record the split first unit `f1(T[i+1])` (after splitting `dch/tch/sch`) and the token's page `pg`.
- **Page-matched distributional divergence metric (no line-start score; calibrated on controls pilot before Voynich)**:
  - Initial blind control piloting (`NC-SHUF-POS`) revealed that comparing a word's pooled after-word distribution against the *book-wide* comparator centroid `q_{-w}` produces a `70–90%` false-positive rate on within-page-shuffled Voynich, because different frequent words live on different pages/sections (e.g., Currier A vs Currier B) with distinct page-level first-unit baselines.
  - To eliminate page/section/Currier confounding completely, for each word `w` in the pool (`{target} U C30` for `T3a`; `{target} U C_iin` for `T3b`), we construct its **exact page-matched expected after-word distribution** `q_page(w)`: the weighted average of the empirical mid-line successor first-unit distributions on the exact pages where `w` occurs, weighted by `w`'s mid-line successor count on each page (excluding `w`'s own tokens on that page when computing the leave-self-out page baseline).
  - Compute **page-matched excess JSD** in bits:
    `JSD_excess(w) = JSD(p_w || q_page(w)) - E_null[JSD(p_w^* || q_page(w))]`
    where `E_null` and `SD_null` are estimated over `B = 500` page-stratified multinomial draws matching `w`'s exact per-page counts `n_{w,pg}` from each page's own baseline (yielding exact sampling-adjusted `JSD_excess(w)`, `Z_JSD(w)`, and `p_page_mult(w)`).
  - **`T3a_after_jsd_rank`**: Rank of `target`'s `JSD_excess` among `{target} U C30` (1 = most distinct from its own page-matched baseline). Criterion (calibrated on `PC-PERIOD-LA` / `PC-PERIOD-CLAUSE` where Latin phonological sandhi `ab/ac/a` occupy ranks 1–3): top quartile (`rank <= floor(0.25 * n_pool)`, i.e., `<= 7/31`) AND `p_page_mult < 0.05`.
  - **`T3b_after_iin_rank`** ("beyond the `-iin` ending"): Rank of `daiin`'s `JSD_excess` among `{daiin} U C_iin` (`C_iin` = all other `-iin` types with `>= 20` MID next-on-line occurrences, excluding `odaiin`), criterion top quartile AND `p_page_mult < 0.05`, PLUS secondary bifolium-stratified permutation G-test (`T3c_g_iin`, `R = 1,999`, `p < 0.05`) directly contrasting `daiin` vs `C_iin` within bifolium.
- **Descriptive breakdown**: Report the top enriched and depleted split first units after `daiin` relative to its exact page-matched baseline `q_page(daiin)` and relative to `C_iin` on shared bifolia.

### Report-Only Item — `odaiin` Positional Counts
- Per `#377`, `odaiin` is reported as **exact positional counts only** (`OP`, `PF`, `LI`, `LF`, `MID`, and fraction of all paragraph ends `PF`), with no significance claims.

## 4. Controls and Gates (Piloted Before Voynich)

1. **`PC-PERIOD-LA`** (Positive, Round 94 `pc_period("latin_bede")`, `10` seeds): Natural Latin sentence periods (`#`). Expected to pass `T1` (`p_gap < 0.05`), `T2` (`rank <= 3/31`), and `T3a` (`JSD_excess` rank `<= 3/31`).
2. **`PC-PERIOD-CLAUSE`** (Positive, `10` seeds): Synthetic clause-terminator planted onto laid Latin at `daiin`-matched rate (mean gap `~12`, gamma/bounded clause spacing CV `~0.45`) followed by clause-initial words with a modest distinct first-unit profile (`35%` shift toward 3 onset classes, independent of line starts). Expected `>= 90%` power on `T1`, `T2`, and `T3a`.
3. **`PC-PERIOD-IT`** (Diagnostic positive, Round 94 `pc_period("italian_prose")`, `5` seeds): Long irregular sentences (`mean ~50` words) — reported to document behavior on high-variance prose just as in Round 94.
4. **`NC-EDGE-MATCHED`** (Negative, `10` seeds): Non-terminator word planted onto laid Latin with `daiin`'s exact positional profile (`~20%` `LI`/`OP`, `~16%` `LF`/`PF`, `~64%` `MID`), randomly distributed within `(page, pos_class)`. Must have false-positive rate `<= 10%` on `T1` and joint Terminator call `0%`.
5. **`NC-EDGE-STRONG`** (Negative confound test, `10` seeds): Non-terminator word with strong line-edge preference (`45%` `LI`, `45%` `LF`, `10%` `MID`) placed randomly within `(page, pos_class)` on Voynich-length lines. **Must trigger `naive_E2` (demonstrating the Round 94 confound) while staying null (`FPR <= 10%`) under `T1_gap_posnull`!**
6. **`NC-ORD-IN-PERIOD`** (Negative, `10` seeds): Ordinary frequent word inside `PC-PERIOD-LA`. Must NOT fire as a terminator (`<= 10%` joint FPR).
7. **`NC-SHUF-POS`** (Negative, `10` seeds): Voynich `10b` tokens permuted within `(page, pos_class)`. Preserves `daiin`'s exact page and line-edge counts while destroying sequential structure and after-word dependencies. Must have `<= 10%` FPR on `T1`, `T2`, `T3a`, `T3b`.
8. **`NC-PLAIN-LA` & `NC-PLAIN-IT`** (Negative, `1` deterministic corpus each): Ordinary frequent word matched to `~816` tokens on laid `latin_bede` and `italian_dante`. Must NOT be classified as terminator.

## 5. Preregistered Decision Rule

| Verdict | Criteria |
|---|---|
| **TERMINATOR-LIKE** | (1) `T1_gap_posnull` `p_gap < 0.05` AND `T2_gap_rank` `z_gap` rank `<= 3/31` (lowest 10% of `C30`); **AND** (2) `T3a_after_jsd_rank` `<= 3/31` AND `T3b_after_iin_rank` in top 10% of `-iin` comparators (`p_g_iin < 0.05`). |
| **PARTIAL / INCONCLUSIVE** | Passes leg (1) OR leg (2) but not both. |
| **NOT A TERMINATOR** | Fails leg (1) (gap dispersion not in lowest 10% or `p_gap >= 0.05`) AND fails leg (2) (after-word first-unit distribution mid-rank against `C30` or `-iin` comparators). |
