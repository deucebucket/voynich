> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 123: `daiin` as a Terminator with a Line-Position-Preserving Null and Comparator Words

- **Issue**: `source issue #377` (Review 3, Proposal 8; complements Round 94 Part 3)
- **Preregistration**: [`scripts123/PREREG123_DAIIN_TERMINATOR.md`](PREREG123_DAIIN_TERMINATOR.md)
- **Controls Pilot**: [`scripts123/1231_controls_pilot.py`](1231_controls_pilot.py) → [`results123/controls_pilot123.json`](../results123/controls_pilot123.json)
- **Voynich Evaluation**: [`scripts123/1232_run_voynich.py`](1232_run_voynich.py) → [`results123/daiin_terminator123.json`](../results123/daiin_terminator123.json)
- **Scope**: Purely structural and statistical measurement. **No decipherment claims and no assigned meanings.**

---

## Verdict: **NOT A TERMINATOR (FALSIFIED)**

Under the line-position-preserving null, comparator-ranked gap dispersion (`C30`), and page-matched whole first-unit after-word distribution (`dch`/`tch`/`sch` split, with no line-start score), **`daiin` behaves as an ordinary high-frequency word with a line-edge preference and standard `-iin` after-word transitions — not as a sentence or clause terminator**:

1. **Gap Dispersion (`T1` & `T2` — FALSIFIED, opposite direction):**
   - Holding every page's exact line-position counts (`OP`, `PF`, `LI`, `LF`, `MID`) fixed (`R = 1,999`), `daiin` has **`CV = 1.4712`** against null **`1.2314`** (`z_gap = +2.781`, `ratio = 1.195`, lower-tail **`p_gap = 0.9900`**; `427` within-paragraph gaps, mean `12.51` words, Fano `27.07`, `2.81%` direct `daiin daiin` adjacency). Its spacing is **more irregular / bursty than random**, the opposite of a sentence terminator.
   - Among the **30 word types nearest in mid-line frequency (`C30`)**, `daiin` ranks **`30 / 31`** on `z_gap` (**`29 / 31`** on raw `CV`, **`27 / 31`** on `ratio`) — far from the preregistered lowest 10% (`<= 3 / 31`), and in fact the second most bursty word in the top-31 pool (only `qokal`, `z = +3.45`, is more irregular).
2. **Whole First-Unit Distribution of Mid-Line After-Words (`T3a` & `T3b`, `dch`/`tch`/`sch` split, no line-start score — BELOW MEDIAN):**
   - Compared against its exact page-matched leave-self-out mid-line successor baseline `q_page(w)`, `daiin` has `JSD_excess = 0.0495 bits` — ranking **`23 / 31`** among `C30` (matched-`n` subsampled rank **`23 / 31`**). Ordinary frequent words (`s` `0.277 bits`, `or` `0.200 bits`, `l` `0.183 bits`, `y` `0.173 bits`, `ar` `0.145 bits`) exhibit `3×–5.6×` stronger after-word first-unit selectivity than `daiin`.
   - **Beyond the `-iin` ending (`T3b`):** Among `daiin` and the `21` other `-iin` word types with `>= 20` mid-line successors, `daiin` ranks **`16 / 22`** on `JSD_excess` (**`17 / 22`** matched-`n` subsampled), below `qokaiin` (`0.127 bits`), `aiin` (`0.091 bits`), `oiin` (`0.090 bits`), `saiin` (`0.085 bits`), and `ykaiin` (`0.076 bits`). Inside every individual Currier and section stratum, the bifolium-stratified G-test contrasting `daiin` against other `-iin` words is **completely NULL** (Currier A `p = 0.286`, Currier B `p = 0.132`, Herbal `p = 0.106`, Stars `p = 0.134`, Biological `p = 0.745`).
   - **Tokenization invariance:** Identical ranks (`T3a = 23/31`, `T3b = 15–16/22`) under `dch/tch/sch` split (primary), unsplit `10b` units, and full `-ch` split (`dch/tch/sch/pch/kch/fch`).
3. **`odaiin` (counts only, per `#377`):**
   - `58` total tokens in `voynich_running` `10b`: `47` `MID` (`81.0%`), `6` `LI` (`10.3%`), `3` `LF` (`5.2%`), **`2` `PF` out of `740` paragraph ends (`0.27%`)**, `0` `OP`.

---

## 1. Blind Controls Pilot (Executed & Audited Before Voynich)

### Pre-Voynich Control Catch (Page/Currier Confound in `T3`)
Before touching any real Voynich number, running `NC-SHUF-POS` (Voynich tokens permuted within `(page, pos_class)`) caught a severe confound in a naive book-wide comparator centroid: comparing a word's pooled after-word distribution against the *book-wide* centroid yielded a **`70–90%` false-positive rate** on within-page-shuffled Voynich, purely because `daiin` concentrates in Currier A / Herbal (`61%` Currier A) while comparators like `chedy`, `shedy`, and `qokaiin` concentrate in Currier B / Stars / Bio with different page-level first-unit baselines.

Switching `T3` to each word's **exact page-matched leave-self-out baseline** `q_page(w)` with a page-stratified multinomial null eliminated the confound completely (`NC-SHUF-POS`: `T3a_fpr = 0.10`, `T3b_fpr = 0.00`, joint `TERM_fpr = 0.00`).

### Calibrated Pilot Results (`scripts123/1231_controls_pilot.py`)

| Control | Seeds | `T1` (`p<0.05`) | `naive_E2` (diag) | `T2` (`<=10%` `z_gap`) | `T3a` (`<=25%` `JSD_exc`) | Joint `TERMINATOR` | Key Diagnostic |
|---|---:|---:|---:|---:|---:|---:|---|
| **`PC-PERIOD-CLAUSE`** (positive, `daiin`-rate clause terminator) | 10 | **1.00** | — | **1.00** | **1.00** | **1.00** | `mean z = -28.79`, `rk_z = 1.0/31`, `rk_exc = 5.0/31` |
| **`PC-PERIOD-LA`** (positive, Round 94 Latin Bede periods) | 10 | **0.90** | — | **0.80** | 0.20* | 0.10* | `mean z = -2.78`, `rk_z = 2.3/31`, `rk_exc = 9.1/31` (`100%` `p_mult < 0.01`) |
| **`PC-PERIOD-IT`** (diag, Round 94 Italian prose ~50w sentences) | 5 | 0.00 | — | 0.00 | 0.00 | 0.00 | Long irregular sentences (known Round 94 limit) |
| **`NC-EDGE-STRONG`** (negative, `80% LI`, `20% MID`, no terminator) | 10 | **0.00** | **0.70** | 0.00 | 0.00 | **0.00** | **`z = +0.07` vs `naive_z = -2.00`** (proves & eliminates Round 94 confound) |
| **`NC-EDGE-MATCHED`** (negative, `daiin`-like edge rates on Latin) | 10 | **0.00** | 0.00 | 0.00 | 0.00 | **0.00** | `z = -0.20` |
| **`NC-ORD-IN-PERIOD`** (negative, ordinary word inside `PC-PERIOD-LA`) | 10 | 0.50 | — | **0.10** | **0.00** | **0.00** | Comparator rank `T2` eliminates Latin non-repetition bias |
| **`NC-SHUF-POS`** (negative, Voynich shuffled within `(page, pos_class)`) | 10 | **0.10** | — | 0.20 | **0.10** | **0.00** | `T3b_fpr = 0.00`; page-matched `q_page(w)` removes Currier confound |
| **`NC-PLAIN-LA`** (`in`, `n=862`) / **`NC-PLAIN-IT`** (`la`, `n=910`) | 2 | **0.00** | — | **0.00** | **0.00** | **0.00** | `rk_z = 24/31`, `19/31`; `rk_exc = 10/31`, `11/31` |

*Note on `PC-PERIOD-LA` `T3a`:* Every seed of `PC-PERIOD-LA` detects `#` against its own page baseline at `p_mult < 0.01` (`JSD_excess ~ 0.067 bits`, `z_jsd ~ +25`), but in Latin `ab`/`ac`/`a` (strict phonological vowel/consonant sandhi) and several prepositions occupy ranks 1–8, placing `#` at mean rank `9.1 / 31` (still upper third). Across **all `52` negative control trials**, joint `TERMINATOR` false-positive rate is **`0 / 52 = 0.00%`**.

---

## 2. Real Voynich Results (`voynich_running` `10b`, `35,070` tokens)

### Positional Counts (`daiin` and `odaiin`)

| Word | Total | `OP` | `LI` (non-`OP`) | `MID` | `LF` (non-`PF`) | `PF` (of `740`) | Line-initial (`OP+LI`) | Line-final (`LF+PF`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`daiin`** | `816` | `1` | `157` | `530` | `98` | `30` (`4.05%`) | `19.36%` | `15.69%` |
| **`odaiin`** *(counts only)* | `58` | `0` | `6` | `47` | `3` | `2` (`0.27%`) | `10.34%` | `8.62%` |

### Tests `T1` & `T2` — Line-Position-Preserving Gap Dispersion & `C30` Comparator Rank

- **`daiin` (`T1_gap_posnull`, `R = 1,999`)**: `n_gaps = 427`, `mean = 12.506`, **`CV = 1.4712`** vs position-null **`1.2314 ± 0.0862`**, **`z_gap = +2.781`**, `ratio = 1.195`, lower-tail **`p_gap = 0.9900`** (`naive_E2`: `z = +2.671, p = 0.9895`). `2.81%` of gaps are `0` (`daiin daiin` directly adjacent).
- **`T2_gap_rank` among `31` types (`daiin` + `C30`)**:
  - Rank on `z_gap`: **`30 / 31`** (96.8th percentile — NOT in lowest 10%)
  - Rank on raw `CV`: **`29 / 31`**
  - Rank on `ratio`: **`27 / 31`**

Most regular (`lowest z_gap`) vs most irregular (`highest z_gap`) words in `{daiin} U C30`:

| Rank (`z_gap`) | Word | `n_tok` | `CV_obs` | `CV_null` | `z_gap` | `p_gap` (lower) | `share_gap0` |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `qokain` | 275 | 0.980 | 1.179 | `-1.171` | 0.084 | 0.020 |
| 2 | `qokaiin` | 260 | 1.068 | 1.243 | `-0.960` | 0.168 | 0.019 |
| 3 | `y` | 304 | 1.104 | 1.187 | `-0.490` | 0.339 | 0.000 |
| 4 | `dy` | 266 | 1.131 | 1.192 | `-0.316` | 0.437 | 0.092 |
| 5 | `shey` | 272 | 1.125 | 1.156 | `-0.238` | 0.435 | 0.017 |
| ... | ... | ... | ... | ... | ... | ... | ... |
| 27 | `qokeey` | 305 | 1.316 | 1.145 | `+1.555` | 0.923 | 0.092 |
| 28 | `chey` | 336 | 1.344 | 1.103 | `+2.130` | 0.970 | 0.017 |
| 29 | `ol` | 517 | 1.452 | 1.210 | `+2.215` | 0.976 | 0.032 |
| **30** | **`daiin`** | **816** | **1.471** | **1.231** | **`+2.781`** | **0.990** | **0.028** |
| 31 | `qokal` | 189 | 1.874 | 1.249 | `+3.449` | 1.000 | 0.038 |

Notice that even the *most* regular word in `C30` (`qokain`, `p = 0.084`) does not reach `p < 0.05`. `daiin` sits at the opposite extreme (`30 / 31`): its occurrences clump into local bursts rather than spacing out like sentence boundaries.

### Tests `T3a` & `T3b` — Whole First-Unit Distribution of Mid-Line After-Words (`dch`/`tch`/`sch` Split, Page-Matched)

- **`T3a_after_c30` (`31` types, `n_after(daiin) = 530`)**:
  - `daiin`: `JSD_raw = 0.0608 bits`, `JSD_null = 0.0113 bits`, **`JSD_excess = 0.0495 bits`**, **`rank_excess = 23 / 31`** (matched-`n` subsampled rank **`23 / 31`**).
  - Top 5 comparators in `C30`: `s` (`0.277 bits`), `or` (`0.200 bits`), `l` (`0.183 bits`), `y` (`0.173 bits`), `ar` (`0.145 bits`).
- **`T3b_after_iin` (`22` `-iin` types with `>= 20` mid-line successors)**:
  - `daiin`: `JSD_excess = 0.0494 bits`, **`rank_excess = 16 / 22`** (matched-`n` subsampled rank **`17 / 22`**).
  - Top 5 `-iin` types: `qokaiin` (`0.127 bits`), `aiin` (`0.091 bits`), `oiin` (`0.090 bits`), `saiin` (`0.085 bits`), `ykaiin` (`0.076 bits`).
- **What actually follows `daiin` (relative to its exact page-matched baseline `q_page(daiin)`):**
  - Enriched: `cth` (`8.1%` vs `2.4%`, `3.36×`), `o` (`20.9%` vs `17.6%`, `1.19×`), `ch` (`20.9%` vs `18.5%`, `1.13×`), `ckh` (`1.9%` vs `0.7%`, `2.59×`).
  - Depleted: `k` (`0.6%` vs `4.2%`, `0.13×`), `a` (`1.5%` vs `4.0%`, `0.38×`), `l` (`0.2%` vs `2.3%`, `0.08×`), `t` (`0.4%` vs `2.3%`, `0.17×`), `qo` (`9.2%` vs `11.6%`, `0.80×`).
  - This is the standard Voynich `-n`-final word-boundary transition preference (C10 bigram structure), weaker in magnitude than `15 / 21` other `-iin` words and `22 / 30` frequency-matched comparators.
- **Sensitivity to `dch`/`tch`/`sch` splitting**:
  - `dts` split (primary): `T3a = 23/31`, `T3b = 16/22` (`JSD_excess = 0.0495`)
  - Unsplit `10b` (`none`): `T3a = 23/31`, `T3b = 15/22` (`JSD_excess = 0.0493`)
  - All `-ch` split (`allch`): `T3a = 23/31`, `T3b = 15/22` (`JSD_excess = 0.0493`)

### Stratified Replication (Currier Dialects & Major Sections)

| Stratum | `n(daiin)` | `T1 z_gap` | `T1 p_gap` | `T2 rank_z` | `T3a rank_exc` | `T3b rank (-iin)` | `G_iin p` (bifolium) | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Currier A** | `498` | `+0.47` | `0.705` | `22 / 30` | `15 / 31` | `2 / 7` | `0.286` | **NOT_TERMINATOR** |
| **Currier B** | `306` | `+3.80` | `1.000` | `31 / 31` | `14 / 31` | `7 / 17` | `0.132` | **NOT_TERMINATOR** |
| **Herbal** | `460` | `-0.49` | `0.344` | `9 / 31` | `12 / 31` | `5 / 8` | `0.106` | **NOT_TERMINATOR** |
| **Stars** | `129` | `+2.32` | `0.974` | `31 / 31` | `23 / 31` | `8 / 11` | `0.134` | **NOT_TERMINATOR** |
| **Biological** | `81` | `+0.39` | `0.671` | `16 / 31` | `8 / 31` | `3 / 4` | `0.745` | **NOT_TERMINATOR** |

Inside every single Currier dialect and every major manuscript section, `daiin` shows **zero gap regularity** (`p >= 0.344`), sits mid-to-bottom rank on gap dispersion, and is **statistically indistinguishable from other `-iin` words** on after-word first-unit distribution (`G_iin p = 0.106–0.745`). The pooled book-wide `T3c_g_iin` (`p = 0.001`) is explained by Currier-A/B mixing across bifolia and disappears completely inside Currier A and Currier B separately.

---

## 3. Limits & What This Closes

- **Closes `#377` cleanly:** Resolves both Review 3 critiques of Round 94 Part 3 (`E2` line-edge confound and `E1` line-start score + `dch`/`tch`/`sch` split) and confirms with passing controls that `daiin` has neither terminator-like spacing nor a terminator-distinct after-word distribution beyond ordinary `-iin` words.
- **Limit on irregular long-sentence prose:** Just as in Round 94, a terminator separating very long, highly variable sentences (`PC-PERIOD-IT`, mean ~50 words) is below the detection threshold of gap regularity; however, `daiin` occurs every `~12.5` words on average (matching `PC-PERIOD-LA` and `PC-PERIOD-CLAUSE`, where detection power is `80–100%`) and is *significantly burstier than random* (`z = +2.78`), ruling out regular clause/sentence termination at `daiin`'s actual rate.
- **`odaiin` (`2 / 740` paragraph ends):** Reported as counts only; too rare at paragraph ends to function as a general paragraph-end marker.
