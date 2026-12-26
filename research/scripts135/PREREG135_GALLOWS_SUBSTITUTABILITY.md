> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 135: Are `p/f` Fancy First-Line Forms of `t/k`? Gallows Substitutability & Context Test (`#169`)

- **Issue**: `source issue #169` (the project owner's question on `p/f` vs `t/k`, `cph/cfh` vs `cth/ckh`, and `p` vs `qo/qot/o/ot`)
- **Date**: 2026-11-24
- **Scope**: Purely distributional and statistical measurement (complements Round 133 `#296`'s geometric difference-image test). **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive (`PC-LATIN-DECORATED`: Bede Latin with planted decorated first-line capitals; `PC-VOY-DECORATED`: Voynich body lines with `80%` planted `t -> p_syn, k -> f_syn` on synthetic first lines) and negative (`NC-SWAP-NULL`: within-stratum shuffled gallows identities) controls (`scripts135/1351_controls_pilot.py`) are executed and audited BEFORE computing real Voynich `p/f` substitutability scores (`scripts135/1352_run_voynich.py`).

---

## 1. Motivation & Competing Hypotheses (from `#169`)

In Voynich paragraph running text, `p` (`~81%`) and `f` (`~78%`) concentrate heavily on **paragraph first lines** (`line_in_paragraph == 1`), and bench forms `cph`/`cfh` follow the exact same first-line spike while `cth`/`ckh` dip on first lines. Four competing structural hypotheses exist:
1. **Specific decorated-pair hypothesis (`p = first-line t, f = first-line k`)**: First-line `p`-words replace `t`-words and `f`-words replace `k`-words, so `p`'s surrounding context/stems specifically match **`t`** over `k`, and `f`'s specifically match **`k`** over `t` (positive **diagonal specificity** `Delta_diag > 0`), both in standalone and bench (`cph/cfh` vs `cth/ckh`) positions.
2. **Reversed pair (`p = k, f = t`)**: Negative diagonal specificity (`Delta_diag < 0`).
3. **Generic gallows / shared-class decoration (`p, f` ≈ generic `{t, k}` without 1-to-1 pairing)**: Both `p` and `f` match gallows `{t, k}` far better than non-gallows candidates (`qo, qot, o, ot, ch, sh, d, s`), but `p` does not specifically prefer `t` over `k` (or `f` over `t`), so `Delta_diag ≈ 0`.
4. **`qo` / `qot` / `o` / `ot` ligature or distinct first-line class**: `p` matches `qo`/`qot`/`o`/`ot` better than `t`/`k`, OR `p/f` stems do not match any body glyph above matched frequency/length nulls.

---

## 2. Exact Substitutability Metrics (Controlling for Candidate Vocabulary Size!)

From `data/eva_words.jsonl`, restrict to paragraph loci (`locus_type[1] == 'P'`), split into **first lines (`lip == 1`)** and **body lines (`lip > 1`)**.

For every source unit `u in {p, f}` on first lines (tested separately on: **(A) word-initial standalone `p/f`**, **(B) all standalone `p/f`**, and **(C) bench gallows `cph/cfh`**) and every candidate replacement `X in {t, k, qo, qot, qok, o, ot, ok, ch, sh, d, s, l, r}` (or `{cth, ckh, ch, sh}` for bench):
1. **Frequency-normalized stem-distribution similarity (`Cos_stem` & `JSD_stem`)**:
   - Extract the residual frame `(left, right)` around `u` in every first-line word (`w = left + u + right`) and around `X` in every body-line word (`w = left + X + right`).
   - Compute **Cosine similarity** (on both raw frequencies and `log(1 + count)`-weighted frequencies so top-2 high-frequency words cannot dominate!) and **1 - Jensen-Shannon divergence** between `P(frame | u, line 1)` and `P(frame | X, body)`!
   - Crucially, `Cos_stem` and `1 - JSD_stem` are **immune to candidate vocabulary-size confounding** (unlike raw hit counts!).
2. **Vocabulary-size-adjusted Hit Enrichment (`Hit_excess(u -> X)`)**:
   - Observed fraction of first-line `u`-words whose replaced form `left + X + right` exists in body text, minus expected hit rate under a **null** replacing `u` frames with random length-matched body frames (`N_perm = 1,000`).
3. **Diagonal Specificity (`Delta_diag`) — the decisive 1-to-1 pairing test**:
   - `Delta_diag(sim) = [sim(p, t) + sim(f, k)] - [sim(p, k) + sim(f, t)]`
   - Tested against an exact **`N_perm = 2,000` permutation null** swapping `{p, f}` labels across first-line `{p, f}` tokens (preserving token counts of `p` and `f`, testing whether `p` and `f` genuinely split into `t`-like vs `k`-like contexts rather than sharing one undifferentiated first-line gallows distribution!).
4. **Within-page / same-paragraph partner coupling (`P_same_page(p -> X)`)**:
   - Fraction of first-line `p`-words on page `P` whose `X`-replaced form occurs in **page `P`'s own body lines**, tested against a within-`(section, currier)` cross-page permutation null (`N_perm = 1,000`).

---

## 3. Blind Controls & Gates (Piloted Before Voynich)

| Control | Setup | Gate |
|---|---|---|
| **`PC-LATIN-DECORATED`** | Bede Latin (`data10/corpora10b.json`), segmented into Voynich-like paragraphs; `80%` of word-initial `c -> C*` and `p -> P*` on line 1 replaced with decorated forms | `C* -> c` and `P* -> p` BOTH rank `#1` on `Cos_stem` & `1 - JSD_stem`; **`Delta_diag > 0, p < 0.005`** |
| **`PC-VOY-DECORATED`** | `30` seeds on Voynich body lines (excluding real `p/f`); designate `20%` of lines as synthetic first lines, plant `80%` `t -> p_syn` and `k -> f_syn` | `p_syn -> t` and `f_syn -> k` rank `#1` in `>= 95%` of seeds; **`Delta_diag` power `>= 0.95`** at `p < 0.01` |
| **`NC-UNDIFFERENTIATED`** | `200` seeds: pool synthetic first-line `{t, k}` tokens and randomly label `80%` as `p_null` and `20%` as `f_null` (matching real `p:f` ratio, NO 1-to-1 split!) | `Delta_diag` FPR at `alpha = 0.05` **`<= 0.10`** |

---

## 4. Preregistered Decision Rule

| Verdict | Criteria |
|---|---|
| **`DECORATED_1TO1_PAIR (p=t, f=k)`** | `p`'s `#1` body match is `t`, `f`'s `#1` body match is `k` (on `Cos_stem` and `1 - JSD_stem`), AND **`Delta_diag > 0` at `p < 0.01`** (and replicated on bench `cph/cfh` vs `cth/ckh`). |
| **`SHARED_GALLOWS_CLASS_NO_1TO1_SPLIT`** | Both `p` and `f` match `{t, k}` far above `{qo, qot, o, ot, ch, sh, d, s}`, but `Delta_diag` is null (`p >= 0.05`) or inverted. |
| **`QO_OR_OTHER_LIGATURE`** | `qo`/`qot`/`o`/`ot` beats `{t, k}` cleanly on `Cos_stem` and `1 - JSD_stem` (and within-page coupling). |
| **`DISTINCT_FIRSTLINE_CLASS`** | Neither `{t, k}` nor `{qo, o}` beats matched random-frame nulls. |
