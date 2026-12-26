> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 111 Addendum A preregistration: `s` as `c`/`e` + hook (`P`) and Round 102 carving test

**Status:** Preregistration ONLY (2026-11-23). **Do NOT implement or run Addendum A scripts yet — this preregistration must merge first before any Addendum A Voynich numbers are computed.**  
**Parent preregistration:** [`scripts111/PREREG111_BENCH_MARKS.md`](PREREG111_BENCH_MARKS.md).  
**Complementary corpus-level preregistration:** `scripts117/PREREG117_STROKE_PRIMITIVES.md` (tests stroke-primitive decompositions across the full script inventory; Addendum 111A tests the project owner's specific `s` / `sh` hook-carving hypothesis on images and corpus `10b`).  
**Rules:** Structural only — no decipherment claims and no meanings assigned to any glyph, hook, or modifier. All text analyses use corpus `10b` (`scripts10/lib10.py`) and `data10/` controls; nulls use `>= 30` seeds; positive and negative controls must pass before Voynich verdicts are read; deviations go in a dated "Deviations" section of the Addendum A report. CPU only (`OMP/MKL/OPENBLAS_NUM_THREADS=2`, `nice -n 10`).

---

## 1. The project owner's discovery and verbatim quotes (2026-11-22, f2r)

While inspecting folio `f2r` on 2026-11-22, the project owner identified EVA `s` (often transcribed `2` in v101) as a two-part glyph composed of a `c`-curve (`e`/`c`) plus an added hook/plume, analogous to `sh` over the `ch` bench:

> [project hypothesis, see Research Questions in the ledger]

**Structural hypothesis under test:** EVA `s` is composed of a `c`/`e` base plus an added plume/hook `P` (`s = e/c + P`), and EVA `sh` is the `ch` bench plus the same (or a related) plume/hook `P` (`sh = ch + P`).

---

## 2. Part 1 — Three image and distribution plume checks

### Plume Check 1: `s` plume vs `sh` plume geometry, curl, and attachment (same pages & hands)

- **Data:** Stroketrace v2 page traces (`params_hash d9231624deddf535`) on the round-22 aligned pages (and `data112/glyph_instances.jsonl.gz` + `data112/r22_crosswalk.json` for hygiene stratification), restricted to pages and hands where both `s` and `sh` occur in sufficient counts (`>= 20` clean instances per hand).
- **Extraction & geometry:** Using the frozen `scripts111/lib111.py` frame (`T`, `xh`), extract the upper/hook stroke pieces of `s` and `sh` (`plume_shape()`, `mark_features()`):
  - Discrete properties: `plume_shape` class (`two` / `arc` / `tick`), `attached` rate, `n_pieces`, `closed`, `position` (`left` / `centre` / `right` relative to the base box).
  - Continuous geometry: `curl_total`, `curl_end`, `after_top_len`, `after_top_drop`, `straight`, `top_h`, `size_len`, `size_w`, `low_h`, `base_x`, `cent_x`, `pen_w`.
- **Comparison design:**
  - Compare `s` plumes vs `sh` plumes **matched within page and within hand** (primary test on `data112`-clean instances; secondary sensitivity on all aligned instances).
  - Test statistic: standardized multivariate centroid distance (L2 norm of within-hand z-scored feature differences, as `v101_shape` in `1116_analysis.py`) and per-feature standardized differences + attachment-rate difference.
  - Null: **1,000** within-page (and within-hand) label permutations of `{s, sh}` among matched instances; Holm-Bonferroni correction over the geometric feature family.
- **Controls (must pass before interpreting `s` vs `sh`):**
  - *Positive control:* Distinguish known-different mark classes (e.g., synthetic `plume` vs `bar` from `1114_synth.py`, or LJS `hook` vs `bar`) with the same distance test (`p < 0.05`).
  - *Negative control:* Random 50/50 within-page split of `sh` plumes (`>= 30` seeds) must show false-rejection rate `<= 0.10`.

### Plume Check 2: `s`↔`c`/`e` twin rate vs `sh`↔`ch` anchor (`40%` vs `1.3%`)

- **Data:** Corpus `10b` (`load_corpus("voynich_running", version="10b")`, 35,070 tokens), using the `scripts100/1062_sh_ch.py` framework.
- **Anchor (already observed in Round 100, `results100/derived/sh_ch.json`):** `sh`↔`ch` word-type twin rate = `40.34%` (`0.4034`) vs `1.28%` (`0.0128`) of 156 frequency-matched random glyph pairs (quoted as `40%` vs `1.3%` in `PREREG111_BENCH_MARKS.md`).
- **Tests:**
  1. `s`↔`e` in corpus `10b` (since EVA `e` is the `c`-curve unit in EVA): word-type twin rate (share of `s`-word types that have an attested twin with that `s` replaced by `e`), word-initial excess `P(initial | s) - P(initial | e)`, and post-glyph remainder length difference.
  2. `s`↔`c` under isolated `c` / v101-aligned tokenizations (`GC2a-n` paired occurrences where `c` is tracked separately from `ch`), reported alongside `s`↔`e`.
- **Null:** All ordered pairs `(X, Y)` of other corpus-`10b` units whose token frequencies lie within `4x` of `s` and `e` (and `>= 30` frequency-matched random pairs), computing empirical rank `p` (fraction of null pairs at least as extreme) with Holm correction across the `s` twin/initial/remainder family.

### Plume Check 3: Word-initial `2` in `2aiin`-type words + `f2r` diagonal stroke intrusion / mess check

- **Word-initial `s` (`2` in `2aiin`-type words):**
  - Identify all word-initial `s` tokens on `f2r` and across the aligned corpus (specifically `saiin` / `2aiin`-type words and all `s`-initial words vs medial/final `s`).
  - Measure: (a) how often initial `s` traces as a `c`/`e`-curve + attached hook vs a single open `2`-stroke vs touching/bridging into the following glyph (`a`, `o`, etc.); (b) whether initial `s` differs in geometry (`plume_shape()`, `curl_total`, `top_h`, `base_x`) from medial/final `s` (within-hand/within-page permutation null, 1,000 permutations); (c) v101 transliteration correspondence (`2` vs other codes) at initial vs non-initial `s`.
- **`f2r` diagonal stroke intrusion / mess check:**
  - Inspect every `s`, `e`, `c`, `ch`, and `sh` instance on folio `f2r` (including the specific `f2r` token(s) the project owner flagged) against `data112/glyph_instances.jsonl.gz` hygiene labels (`CLEAN`, `INTRUSION`, `MERGED`, `FRAGMENT`, `DRAWING`, `AMBIGUOUS`) and stroketrace v2 component structure (`comp`, `comp_top` reaching into the line above, or diagonal strokes crossing from adjacent lines/labels).
  - Report separately: (a) `data112`-clean `f2r` instances vs intrusion/merged-flagged `f2r` instances, and (b) whether the apparent hook/two-symbol morphology on `f2r` persists when restricted strictly to `CLEAN` instances with no interlinear diagonal intrusion.

---

## 3. Part 2 — Full Round 102 carving test (`s = e/c + P`, `sh = ch + P`)

Following [`scripts102/PREREG102_GLYPH_GROUPS.md`](../scripts102/PREREG102_GLYPH_GROUPS.md) Instrument **I1**, every candidate carving is scored on **the exact same underlying corpus `10b` word strings** (`voynich_running`, 35,070 tokens) in **bits per word token** on held-out pages (5 page-level folds, seed 102; Witten-Bell lexical model + order-4 interpolated Kneser-Ney `D = 0.75` unit n-gram model; lower bits/word is better). Every carving is **lossless** (deterministic 1-to-1 or contextual round-trip reconstruction of the original `10b` token stream).

### 3.1 Candidate carvings and extensions

Base references: `B0` (EVA corpus `10b` units) and `B1` (`B0` with `dch, tch, sch, pch, fch -> letter + ch`, as defined in `PREREG102`). All variants are scored against their matching un-carved base (`B0` or `B1`):

| Family | ID | Carving rule | Purpose |
|---|---|---|---|
| Single-glyph | `S_SUF` | `s -> e + P_s` (suffix `P`) | Does carving `s` alone help? |
| Single-glyph | `S_PRE` | `s -> P_s + e` (prefix `P`) | Prefix vs suffix ordering for `s` |
| Single-glyph | `SH_SUF` | `sh -> ch + P_sh` (suffix `P`) | Does carving `sh` alone help? |
| Single-glyph | `SH_PRE` | `sh -> P_sh + ch` (prefix `P`) | Prefix vs suffix ordering for `sh` |
| Shared `P` | `BOTH_SHARED_SUF` | `s -> e + P`, `sh -> ch + P` | Primary the project owner test (shared suffix hook `P`) |
| Shared `P` | `BOTH_SHARED_PRE` | `s -> P + e`, `sh -> P + ch` | Primary the project owner test (shared prefix hook `P`) |
| Separate `P` | `BOTH_SEP_SUF` | `s -> e + P_e`, `sh -> ch + P_ch` | Tests whether sharing `P` outperforms separate modifiers |
| Separate `P` | `BOTH_SEP_PRE` | `s -> P_e + e`, `sh -> P_ch + ch` | Separate prefix modifiers |
| Extension 1 (gallows roof / bench) | `EXT_ROOF` | `BOTH_SHARED_{PRE,SUF}` + bench-gallows de-carving (`cth/ckh/cph/cfh -> c + t/k/p/f + h` or `B1` `dch/tch/sch/pch/fch -> letter + ch` and roofed `para_*` gallows separation if present in unit stream) | Interaction with gallows/roof carving |
| Extension 2 (bent leg) | `EXT_BENT` | `BOTH_SHARED_{PRE,SUF}` + bent-leg carving (`p -> t + B`, `f -> k + B`, `cph -> cth + B`, `cfh -> ckh + B`, suffix & prefix tested) | Interaction with the project owner's Round 102 `p/t`, `f/k` modifier |
| Extension 3 (combined) | `EXT_ALL` | `BOTH_SHARED_{PRE,SUF}` + `EXT_ROOF` + `EXT_BENT` | Full multi-modifier decomposition |

*(Note: where EVA `c` only appears inside `ch`/`cth`/`ckh`/`cph`/`cfh` in `10b` and isolated `c` is rare/absent, `e` represents the `c`-curve base in `B0`/`B1`; any `10b` tokens containing isolated `c` are also tested under `c` vs `e` sensitivity.)*

- **Secondary I2 check:** For shared-`P` models, apply `PREREG102` Instrument **I2** (`IG_frame` and feature `MI`) to the distinction `P` on `e/c` (formerly `s`) vs `P` on `ch` (formerly `sh`), calibrated against `PREREG102`'s distinct-letter and allograph references.

### 3.2 Nulls, multiple-testing correction, and decision rule

- **Null (`>= 30` seeds; 30 primary, 100 for `BOTH_SHARED_*` vs `BOTH_SEP_*`):** **Frequency-matched random recarvings** — random 1-to-2 unit carvings replacing glyphs matched within a factor of 2 of the token frequency of `s` and `sh` (testing both random separate 1-to-2 splits and random shared-modifier pairs `(X -> A + P*, Y -> B + P*)` where `X, Y` match `s, sh` frequencies and `A, B` match `e, ch` frequencies).
- **Multiple-testing correction:** **Holm-Bonferroni** across the preregistered family of carving candidates (`S_*`, `SH_*`, `BOTH_*`, `EXT_*`), applied to the one-sided normal `p` of `z` (lower held-out bits/word than the null). Report for every candidate: held-out `bits/word`, `Delta(S) = L(S) - L(base)`, null mean and SD, `z`, empirical rank `p`, normal `p`, Holm-adjusted `p`, and per-hand `Delta` sign consistency across hands 1, 2, and 3.
- **Verdict criteria (per `PREREG102`):**
  - **Supported:** Holm `p < 0.05` **and** `Delta(S) <= 0` (beats or matches un-carved base) **and** consistent sign in hands 1, 2, and 3 (each hand's pages held out as test fold).
  - **Shared-`P` specificity criterion:** `BOTH_SHARED` must achieve lower (or non-inferior within 0.001 bits/word) held-out bits/word than `BOTH_SEP` AND outperform random shared-base pairings (`z <= -2`).
  - **Better than chance, not better than base:** Holm `p < 0.05` with `Delta(S) > 0`.
  - **Not supported:** otherwise.

### 3.3 Mandatory controls (must pass before Voynich carving verdicts are read)

1. **Positive control — Latin separable diacritic:**
   - Source: `latin_bede` and `latin_caesar` (`data10/`).
   - Distortion `D`: simulate a fused-diacritic orthography where separable diacritics — specifically **`e + caudata` (`ę`)** (or high-frequency inflectional/nasal markings: e.g., `e` + caudata/macron on vowel endings and **barred letters** such as Cappelli-style barred `n`/`m`/`p`/`q` for `-um`/`-us`/`-que`/nasal suspension, as in `PREREG102` PC-6) — are written as opaque single characters in `D`.
   - Test: score re-carving those opaque symbols back into `base + diacritic` (`P`) under the exact same I1 pipeline and `>= 30` frequency-matched random recarvings.
   - **Pass gate:** the true separable-diacritic carving achieves `Delta(S) <= 0` against `D`, `z <= -3` (Holm `p < 0.05`) against the frequency-matched random recarving null, and beats wrong-base / non-shared recarvings in both Latin texts.
2. **Negative control — random glyph split must NOT help:**
   - On Voynich `10b` (and on un-distorted `latin_bede` / `latin_caesar`), apply `>= 30` seeded random 1-to-2 glyph splits (`X -> Y + P*` on frequency-matched common glyphs that have no known separable diacritic).
   - **Pass gate:** random splits must NOT beat the base (`Delta > 0` in `>= 90%` of draws; false-support rate `<= 0.10`). If `> 10%` of random splits are called "supported", the I1 carving rule is declared anti-conservative and Voynich verdicts are withheld as not interpretable.

---

## 4. Planned outputs (only after merge of this addendum)

- Scripts: `scripts111/1119_s_hook_plumes.py` (Plume Checks 1–3) and `scripts111/1119b_s_hook_carving.py` (Round 102 I1 carving test + Latin diacritic & random-split controls).
- Results: `results111/addendum111a_plumes.json`, `results111/addendum111a_carving.json`, and contact sheets under `results111/addendum111a/`.
- Report: `scripts111/REPORT111A_S_HOOK_CARVING.md` (verdict first, the project owner verbatim, controls, all 3 plume checks, carving table with Holm, deviations, limits).
