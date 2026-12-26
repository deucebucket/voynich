> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 129 Report: Pharma Label to Matched Herbal Page at Glyph-Fragment Level (`#297`)

- **Issue**: `source issue #297` (Review 1, Proposal 10; extends Round 48 Part 4 `R1`)
- **Preregistration**: `scripts129/PREREG129_PHARMA_FRAGMENTS.md`
- **Controls Pilot**: `scripts129/1291_controls_pilot.py` → `results129/controls_pilot129.json` (**`ALL CONTROLS PASS: True`**)
- **Voynich Run**: `scripts129/1292_run_voynich.py` → `results129/pharma_fragments129.json`
- **Scope**: Purely structural and statistical measurement. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict: **`NOT_SHOWN / NULL`** (across all 5 variants)

Round 48 (`R1`) found `0 / 20` exact whole-word matches between pharmaceutical plant-fragment labels and their visually matched herbal pages (`results48/repeats.json`). Review 1 (`#297`) asked whether the label words recur inside the herbal running text in **inflected or affixed form** — detectable at the **glyph-fragment (`>= 4`-unit contiguous substring) level** even when exact whole-word matching fails.

Using the exact `20` documented pharma-fragment → herbal-page links, `K = 10` `(hand, currier)`-and-length-matched comparison herbal pages per link, and an exact target-page-coupled null model calibrated on blind controls BEFORE touching Voynich:

1. **Controls pass cleanly (3/3)** — proving the fragment detector has high power precisely where whole-word matching fails (`0/10` exact hits on inflected Dutch *Cruydeboeck* plant names → `10/10` fragment hits, `p_holm = 0.0003`; `90%–93%` power on planted 4-unit affixed Voynich stems in `5/20` links) while holding permutation false-positive rate controlled (`NC-PERM` `any_holm FPR = 0.060`).
2. **Real Voynich is `NOT_SHOWN / NULL` across every metric and every subset:**
   - Primary (`20` links, `10b` EVA units, `k >= 4`):
     - **`F4_any4`** (any `>= 4`-unit substring): **`6 / 20`** vs null **`4.43 ± 1.57`** (`p = 0.241`, **`p_holm = 0.482`**)
     - **`F4_core4`** (non-affix `>= 4`-unit interior/stripped core): **`2 / 20`** vs null **`2.11 ± 1.10`** (`p = 0.703`, **`p_holm = 0.703`**)
     - **`F4_idf`** (IDF-weighted max shared `>= 4`-gram percentile): **`0.550`** vs null **`0.500 ± 0.047`** (`z = +1.07`, `p = 0.152`, **`p_holm = 0.456`**)
     - Secondary: `F4_rare4` **`4 / 20`** vs `3.44 ± 1.48` (`p = 0.468`); `F4_maxlen` **`0.548`** (`z = +1.05`, `p = 0.154`).
   - Identical under `dch/tch/sch` split (`6/20`, `2/20`, `0.550`), null at `min_k = 3` (`13/20` vs `13.53`, `p_holm = 1.0`), null on strict-assignment links (`n = 17`, `p_holm >= 0.291`), and null on `tier == "same"` links (`n = 5`, `F4_core4 = 0/5`, `p_holm >= 0.289`).

Affixation / inflection of a shared `>= 4`-unit glyph stem does **not** explain the `0 / 20` Round 48 whole-word null between pharma labels and matched herbal pages.

---

## 1. Blind Controls Pilot (`1291_controls_pilot.py`)

All controls were run and locked before computing any real Voynich scores (`results129/controls_pilot129.json`):

| Control | Setup | Result | Gate |
|---|---|---|---|
| **`PC-CRUYDE-INFLECT`** | `10` Dutch *Cruydeboeck* herbal chapters (`common48`); plant-name labels have endings deliberately altered so exact whole-word hits = **`0 / 10`** | `F4_any4 = 10/10` (null `3.73`, `p_holm = 0.0003`); `F4_core4 = 10/10` (null `1.54`, `p_holm = 0.0003`); `F4_idf = 0.965` (`z = +6.32`, `p_holm = 0.0003`) | **PASS** |
| **`PC-VOY-PLANT`** | `30` seeds; plant `5 / 20` matched Voynich herbal pages with an affixed copy (`prefix + 4-unit label stem + suffix`) | Power: `F4_core4 = 0.933`, `F4_idf = 0.900`, `any_holm = 0.900` (`F4_any4 = 0.733`) | **PASS** |
| **`NC-PERM`** | `150` permutations of target herbal pages across the `20` links, scored under exact target-page-coupled null | `any_holm FPR = 0.060` (`F4_core4 = 0.053`, `F4_any4 = 0.087`) | **PASS** |

*Calibration note*: An initial independent-Bernoulli null showed inflated `NC-PERM` FPR (`0.12–0.20`) because duplicate herbal targets across the 20 links induce positive correlation and some Herbal B strata have slightly fewer than `10` peers. Switching to an exact **target-page-coupled permutation null** over each link's symmetric `(K + 1)` peer pool (target + its `K` matched comparison pages) brought `NC-PERM any_holm FPR` to `0.060` while preserving `90%–93%` planted-signal power.

---

## 2. Voynich Results (`1292_run_voynich.py`)

### Summary Across All 5 Runs

| Run | Links (`n`) | `F4_any4` (obs / null, `p_holm`) | `F4_core4` (obs / null, `p_holm`) | `F4_idf` (pct, `z`, `p_holm`) | `F4_rare4` (obs / null, `p`) | Verdict |
|---|---:|---|---|---|---|---|
| **`primary_all20_10b`** (`k >= 4`) | 20 | `6/20` vs `4.43 ± 1.57` (`0.482`) | `2/20` vs `2.11 ± 1.10` (`0.703`) | `0.550` (`+1.07`, `0.456`) | `4/20` vs `3.44` (`0.468`) | **`NOT_SHOWN_NULL`** |
| `sensitivity_dts_split` (`k >= 4`) | 20 | `6/20` vs `4.43 ± 1.57` (`0.482`) | `2/20` vs `2.11 ± 1.10` (`0.703`) | `0.550` (`+1.07`, `0.456`) | `4/20` vs `3.44` (`0.468`) | **`NOT_SHOWN_NULL`** |
| `sensitivity_min3` (`k >= 3`) | 20 | `13/20` vs `13.53 ± 1.59` (`1.000`) | `5/20` vs `3.99 ± 1.33` (`1.000`) | `0.518` (`+0.28`, `1.000`) | `5/20` vs `4.61` (`0.514`) | **`NOT_SHOWN_NULL`** |
| `strict_assignment` (`k >= 4`) | 17 | `6/17` vs `4.10 ± 1.51` (`0.348`) | `2/17` vs `1.70 ± 1.00` (`0.555`) | `0.571` (`+1.36`, `0.291`) | `4/17` vs `3.03` (`0.353`) | **`NOT_SHOWN_NULL`** |
| `same_tier_only` (`k >= 4`) | 5 | `3/5` vs `1.59 ± 0.90` (`0.314`) | `0/5` vs `0.50 ± 0.50` (`1.000`) | `0.650` (`+1.40`, `0.289`) | `2/5` vs `1.22` (`0.358`) | **`NOT_SHOWN_NULL`** |

### All 6 Observed `>= 4`-Unit Substring Matches (`primary_all20_10b`)

| Pharma → Herbal | Tier | Label word | Shared `>= 4`-unit fragment | `core4`? | `rare4`? | Null hit rate `p_i` (`any4`) |
|---|---|---|---|---:|---:|---:|
| `f88v#22 → f94v` | similar | `dararda` | `a.r.a.r` (`k=4`) | 0 | 1 | `0.40` |
| `f89r1#28 → f30r` | similar | `otorain` | `o.r.a.i.n` (`k=5`) | **1** | 1 | `0.50` |
| `f99v#95 → f44r` | similar | `otoldy` | `o.t.o.l` (`k=4`) | **1** | 0 | `0.60` |
| `f102r2#212 → f18v` | same | `koldarod` | `d.a.r.o` (`k=4`) | 0 | 1 | `0.40` |
| `f102r2#213 → f23r` | same | `odalydary` | `o.d.a.l` (`k=4`) | 0 | 0 | `0.40` |
| `f102v1#240 → f19r` | same | `loralody` | `l.o.d.y` (`k=4`) | 0 | 1 | `0.00` |

Notice how 5 of the 6 `any4` matches come from labels whose `>= 4`-unit fragments already match `40%–60%` of random `(hand, currier)`-and-length-matched herbal pages (`p_i = 0.40–0.60`). When restricted to non-affix interior/stripped stems (`F4_core4`), observed hits (`2/20`) sit slightly **below** the matched null expectation (`2.11/20`), and `tier == "same"` has `0/5` `core4` hits.

---

## 3. Implications & Scope

- **Extends Round 48 (`R1`)**: Even when exact whole-word matching is relaxed to `>= 4`-unit contiguous substrings (which recovers `10/10` inflected *Cruydeboeck* plant names at `p_holm = 0.0003` and achieves `90%–93%` power on `5/20` planted affixed Voynich stems), the `20` visually matched pharma-fragment → herbal-page pairs show **no statistically significant fragment-level lexical overlap** beyond `(hand, currier)`-and-length-matched herbal pages.
- **Power boundary**: Because `n = 20` links is modest, this test reliably rules out `>= 5 / 20` (`>= 25%`) links carrying a shared `>= 4`-unit stem (`90%–93%` power); very sparse carryover (`1–2` links out of `20`, or stems `< 4` units) cannot be distinguished from Voynich's dense baseline substring sharing (`13.5/20` at `k >= 3`).
- **Strictly non-decipherment**: This measures only string/fragment recurrence between visually matched folios and makes no claim about meaning or language.
