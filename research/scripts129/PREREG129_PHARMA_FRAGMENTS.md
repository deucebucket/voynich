> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 129: Pharma Label to Matched Herbal Page at Glyph-Fragment Level

- **Issue**: `source issue #297` (Review 1, Proposal 10; extends Round 48 Part 4 `R1`)
- **Date**: 2026-11-24
- **Scope**: Purely structural and statistical measurement. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive (`PC-CRUYDE-INFLECT`: Cruydeboeck plant-name stems with inflection/ending altered) and negative (`NC-PERM`: permuted pharma-to-herbal link targets) controls (`scripts129/1291_controls_pilot.py`) are executed and audited BEFORE computing any real Voynich fragment-hit counts (`scripts129/1292_run_voynich.py`).

## 1. Motivation (from Review 1 & Round 48)

Round 48 (`scripts48/483_labels.py`) tested whether a pharmaceutical plant-fragment label word occurs as a whole exact word (or 1-edit word) on the visually matched herbal folio (`20` documented visual repeat links with labels in `results48/repeats.json`), finding `0 / 20` exact hits. Review 1 (`review/REVIEW_37_68.md` §5, issue `#297`) noted that if pharmaceutical labels are plant names used inside the herbal running text in **inflected or affixed form** (with different prefixes/suffixes), whole-word matching can miss a real link whereas **glyph-fragment (`>= 4`-unit substring) matching** catches it.

## 2. Fragment Definitions & Statistical Test

- **Links**: The exact `20` documented pharma-fragment → herbal-page links with label words and herbal paragraph text from `results48/repeats.json` (plus the strict ZL-comment / order-assigned subset and the `tier == "same"` subset as secondary checks).
- **Comparison pages (`K = 10` per link)**: Identical to Round 48 (`comparison_pages`): the 10 nearest-length herbal pages matching `(hand, currier)` of the target herbal folio (excluding the target folio itself).
- **Primary fragment statistic (`F4_CORE`, per `#297`)**:
  - For each label word `w` tokenized into `10b` EVA units `u = (u_1, ..., u_m)` (also checked under `dch/tch/sch` split as secondary sensitivity):
    - **Primary (`F4_max_sub`, per `#297`)**: Take the label word's **longest shared contiguous unit n-gram** (minimum `k >= 4` units; if `len(u) == 4`, `k = 4`; if `len(u) >= 5`, test all contiguous `k`-grams of length `k >= 4` AND specifically the **longest** internal/stripped stem of length `k >= 4` — we test both **`F4_any4`** [any contiguous `>= 4`-unit substring of the label word appears as a substring of any paragraph word on the herbal page] and **`F4_max_k`** [the label's longest substring of length `k >= 4` matching a non-trivial core, i.e., stripping 1 prefix/suffix unit or exact `max_shared_ngram >= 4`], plus **`F4_idf`** [IDF-weighted max shared `>= 4`-gram score so ubiquitous affixes like `daiin`/`chedy` cannot flood random pages!]).
    - **Exact per-link hit probability null (`N_draw = 10,000`)**: For each link `i`, compute the exact hit indicator `h_i in {0, 1}` on the matched herbal page AND the empirical hit rate `p_i` across its `10` `(hand, currier)`-and-length-matched comparison pages, then sum `H = sum_i h_i` vs Monte Carlo sum of independent `Bernoulli(p_i)` draws (plus a **within-pair rank / enrichment test** on continuous `max_shared_len` and `F4_idf`, which has higher power when `F4_any4` has high base rate!).

## 3. Controls & Gates (Piloted Before Voynich)

1. **`PC-CRUYDE-INFLECT` (Positive control, per `#297`)**: Real Dutch Cruydeboeck herbal chapters (`common48.cruydeboeck_chapters()`), where each plant-name label has its inflection/ending **deliberately altered** (dropping/mutating the last `1–2` letters and adding an alternate suffix, so exact whole-word matching drops near `0%` while the `>= 4`-char stem still appears inside the chapter's inflected plant words!). MUST detect enrichment at `p < 0.05` on `F4_any4`, `F4_idf`, and `max_shared_len` (confirming power where Round 48 whole-word `R1` fails!).
2. **`PC-VOY-PLANT` (Positive control on Voynich vocabulary, `30` seeds)**: Plant an affixed copy (`prefix + label_stem + suffix`, keeping a `4`-unit stem from the label word!) into `5` of the `20` matched herbal pages (matching `#297`'s expected effect `4–6 of 20 links`). Measures exact detection power on Voynich's own glyph statistics!
3. **`NC-PERM` (Negative control, `200` permutations)**: Permute target herbal pages randomly across the `20` documented Voynich links. False-positive rate at `alpha = 0.05` MUST be `<= 0.10` across all primary metrics (`F4_any4`, `F4_core4`, `F4_idf`).

## 4. Preregistered Decision Rule

| Verdict | Criteria (Holm-corrected across the 3 primary fragment metrics `F4_any4`, `F4_core4`, `F4_idf`) |
|---|---|
| **`FRAGMENT_LINK_SUPPORTED`** | At least one certified primary fragment metric passes `p_holm < 0.05` (enrichment of matched herbal page over length/hand/Currier-matched comparison pages) and survives strict assignment + `tier == "same"` checks. |
| **`NOT_SHOWN / NULL`** | No certified fragment metric reaches `p_holm < 0.05` (with `PC-CRUYDE-INFLECT` and `PC-VOY-PLANT` verifying power). |
