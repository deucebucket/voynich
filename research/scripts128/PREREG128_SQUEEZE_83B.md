> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 128: Round 83b — Squeeze with Initial and Final Positional Signs and a Line-Coupled Source

- **Issue**: `source issue #373` (Review 3, Proposal 4; revises Round 83)
- **Date**: 2026-11-24
- **Scope**: Purely structural, cryptographic-model, and information-theoretic measurement. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive (`PC-PLANT` with TTR-matched FIT/EVAL halves) and negative (`NC-FINAL-ONLY`, `NC-SHUF-VOY`) controls (`scripts128/1281_controls_pilot.py`) are executed and audited BEFORE evaluating real Voynich held-out EVAL (`scripts128/1282_run_voynich.py`).

## 1. Motivation (from Review 3 & Round 83)

Round 83 (`scripts83/REPORT83_SQUEEZE_FINAL_SIGN.md`) showed that a **final-only** positional-sign squeeze (`q = 0`) cannot simultaneously match Voynich's word-break predictability (`F1 = 0.855`) and edge lock-in (`edge = 0.533`). Review 3 (`review/REVIEW_80_94.md` §5, issue `#373`) identified three gaps:
1. **Initial + final positional signs (`q > 0, p > 0`)**: Edge lock-in also counts word-initial lock-in (`qo`, `ch`, `sh`, ...); Review 3's spot check showed `p = 0.75, q = 0.50` simultaneously matches `F1 = 0.857` and `edge = 0.513–0.531`, while pushing `h2` up to `2.90`.
2. **Missing unigram entropy (`h1`) and sign inventory size (`n_sym`, `n_sym99`)**: Round 83 matched `h2` with only `12–14` signs and `h1 ~ 2.7 bits` against Voynich's `h1 = 3.99 bits` and `n_sym99 = 23` (`107` total signs including rare `@`-codes).
3. **Line-coupled source & TTR-matched controls**: Round 83's prose sources (`Bede`, `Decameron`) lacked adjacent-line coupling (`cpl ~ 1.00`), and its control split failed to match `ttr` between FIT and EVAL.

## 2. Extended Squeeze Family `S(K, q, p)` & Three Source Arms

### Source Arms (all word-length matched on FIT and line-bounded)
1. **`IT`**: `italian_prose` with Round 83 orthographic units.
2. **`LA`**: `latin_bede` with Round 83 scribal abbreviation + contraction (`T` chosen on FIT to match Voynich `wl`).
3. **`ACC`** *(line-coupled source per `#373`)*: Medieval English/Latin `durham_accounts` + `richmond_inventories` entries (`data63/units63.json`, each entry laid as one line-bounded unit truncated/padded to Voynich line lengths so adjacent lines naturally carry real entry-to-entry C11 coupling!), abbreviated/contracted on FIT to match Voynich `wl`.

### Positional-Sign Squeeze Family
Given a `K`-key partition of the source alphabet (`K in {6, 8, 9, 10, 12, 15, 18, 22}`), final sign rate `p in {0.0, 0.50, 0.65, 0.75, 0.85, 0.95, 1.0}`, and initial sign rate `q in {0.0, 0.25, 0.40, 0.50, 0.60, 0.75, 1.0}` (applied to words of length `>= 2`):
- **Variant `key` (`init_key + fin_key`)**: initial sign = `K + key[u_0]`, final sign = `2K + key[u_{-1}]` (max `3K` signs).
- **Variant `letter` (`init_letter + fin_letter`)**: initial sign = `K + u_0`, final sign = `K + |alpha| + u_{-1}` (allows rich positional inventory up to `K + 2|alpha|` signs).
- **Partition optimization on FIT**: For each `(arm, variant, K, q, p)`, run random-restart + coordinate hill-climbing over partitions on **FIT ONLY** minimizing standardized distance across the core metric set `M_CORE = {h2, h1, wl, ttr, F1, edge, n_sym99}`, select the top FIT configurations, and evaluate strictly on held-out **EVAL**!

## 3. Metrics & Own-Half Tolerance Yardstick (`M11`)

Evaluated identically on FIT and held-out EVAL:
- **Word-level core (`7` primary metrics)**: `h2` (bigram conditional entropy), **`h1` (unigram entropy, NEW)**, `wl` (mean word length), `ttr` (type-token ratio), `F1` (1-glyph word-break F1), `edge` (positional edge lock-in), and **`n_sym99` (effective 99%-coverage sign count, NEW; raw `n_sym` also reported)**.
- **Additional Round 83 metrics (`4` metrics)**: `hapax`, `dbl`, `close` (line-break MI excess), **`cpl` (adjacent-line ED1 lag-1 ratio)**.
- **Tolerance yardstick**: Measured from Voynich's own FIT-vs-EVAL half difference (`|V_FIT - V_EVAL|`, floored at realistic sampling SE: `tol(h2) = 0.15`, `tol(h1) = 0.15`, `tol(wl) = 0.25`, `tol(ttr) = 0.04`, `tol(F1) = 0.03`, `tol(edge) = 0.04`, `tol(n_sym99) = 4`, `tol(cpl) = 0.06` — exact empirical FIT-vs-EVAL spreads verified in `1281_controls_pilot.py`).

## 4. Controls (Piloted Before Real Voynich EVAL)

1. **`PC-PLANT` (Positive control — TTR-matched interleaved FIT/EVAL split!)**: Planted `K = 9, q = 0.50, p = 0.75` (`key` and `letter` variants) on an interleaved block split where FIT and EVAL are **matched on `ttr`** (`|ttr_FIT - ttr_EVAL| < 0.01`, fixing Round 83's control defect!). FIT search → EVAL readout MUST classify as **`VIABLE`** (matching all 7 core metrics within tolerance).
2. **`NC-FINAL-ONLY` (Negative control, `q = 0` restricted)**: Final-only squeeze on `IT`, `LA`, `ACC` MUST classify as **`NOT_VIABLE`** by missing `edge` (reproducing Round 83!).
3. **`NC-SHUF-VOY` (Negative control)**: Within-page shuffled Voynich — matches word-level metrics while destroying `cpl` (`cpl ~ 1.00` vs Voynich `1.19`).

## 5. Preregistered Decision Rule

| Verdict | Criteria (evaluated strictly on held-out **EVAL**) |
|---|---|
| **`VIABLE`** | At least one FIT-selected `(arm, variant, K, q, p)` matches **ALL 6 core word-level targets** (`h2`, `h1`, `wl`, `F1`, `edge`, `n_sym99`) simultaneously within tolerance on EVAL (and `cpl >= 1.10` on the line-coupled `ACC` arm). |
| **`NOT_VIABLE`** | Every FIT-selected `(K, q, p)` across all arms and variants misses at least one of `{h2, h1, edge, F1, n_sym99}` outside tolerance on EVAL (and the Pareto frontier confirms `h2` or `h1` misses whenever `F1` and `edge` match). |
