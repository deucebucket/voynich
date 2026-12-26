> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 117: Compositional Stroke-Primitive Grammar & Wave-3 Proposal B (Shared Chassis + Swapped Middle)

**Issue:** `#480` (Refs `#169`, `#181`, `#447`)  
**Preregistrations:** [`scripts117/PREREG117_STROKE_PRIMITIVES.md`](PREREG117_STROKE_PRIMITIVES.md) (`PR #460`) and [`docs/ideas/PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.md`](../docs/ideas/PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.md) (Proposal B + Ledger Fixes #5–#7)  
**Code:** [`scripts117/1171_stroke_primitives_suite.py`](1171_stroke_primitives_suite.py)  
**Machine-readable outputs:** [`results117/stroke_primitives117.json`](../results117/stroke_primitives117.json) (mirrored at `out/stroke_primitives117.json`)  
**Scope:** Structural, distributional, and geometric measurements only. No decipherment claims, no meanings or translations assigned.

---

## 1. Executive Summary & Verdicts

the project owner proposed that the Voynich glyph inventory behaves as a compositional stroke-primitive system built from a small recurring kit (`c/e` curves, `i` minims, closing hooks, and gallows loop/leg combos):
> [project hypothesis, see Research Questions in the ledger]

We executed all four preregistered Round 117 test batteries (**T1–T4**) and **Wave-3 Proposal B** on corpus `10b` (with stratified 50/50 FIT/EVAL split by `section × Currier × hand`: `FIT = 108` pages / `18,075` words, `EVAL = 99` pages / `16,995` words) and replicated on independent transliterations `RF1b-e` (`17,050` EVAL words) and `GC2a-n` (v101, `18,364` EVAL words), incorporating all three methodological fixes required by [`docs/ledger/VOYNICH_PROVABLE_EVIDENCE_LEDGER.md`](../docs/ledger/VOYNICH_PROVABLE_EVIDENCE_LEDGER.md):
1. **Non-circular T2b negative control (`100%` lossless 17-letter Latin/Italian minim map):** The draft's lossy 10-letter Latin minim map (`i, u, n, m, r, c, e, o, a, s`, which collapsed `5/10` letters into `'i'`, `'i','i'`, `'o'`) is replaced by a **100% lossless, cardinality-matched 17-letter** decomposition (`17/17` unique tuples on both `latin_bede` and `italian_dante`).
2. **Direct `2×2` Parallel-vs-Crossed Gallows Contrast:** In addition to testing `(k→f, t→p)` against 500 frequency-matched random 4-tuples, we directly test the parallel contrast `(k→f) + (t→p)` against the crossed contrast `(k→p) + (t→f)` via 300 bifolium-blocked bootstrap resamples.
3. **Expanded Pre-1500 Paleographic Negative-Control Pool (`N = 12`) & Locked `K = 6` MDL Solver for T3:** Compound EVA ligatures (`ch, sh, ckh, cth, cph, cfh, qo, ii, iii, iiii`) are excluded from T3, and single-glyph Voynich hands (`Hands 1–5` + unified v3) are benchmarked at locked `K = 6` (`K ∈ {4, 6, 8}` sensitivity) against `12` pre-1500 historical negative-control hands (`LJS 174 Prague 1401 Bastarda`, `5` Gabriel de Lavinde 1379 hands with `≥18` lowercase letters, and `6` Gothic Textura/Fraktur bookhands) plus `3` compositional positive controls (`Cistercian numerals`, `Bastarda base+modifier`, and `Featural stroke-modifier`).

| Hypothesis / Test Family | Primary Result on `10b` EVAL (`16,995` words) | Verdict |
|---|---|---|
| **H1 (`T1a, T1b, T1c`):** Curved right leg on `f`/`p` acts as a uniform parallel modifier of two-legged `k`/`t` (`{1-loop, 2-loop} × {2-legs, curved-leg}`) | Against 500 frequency-matched 4-tuples: `T1a` positional-shift cosine `= +0.9021` (`z = +1.56`, `p_emp = 0.0640`, `p_holm = 0.1756`); `T1b` slot-2 log-odds `r = +0.6779` (`z = +1.63`, `p_emp = 0.0585`, `p_holm = 0.1756`); `T1c` stem-swap rate `= 0.0975` (`z = +0.76`, `p_emp = 0.1865`, `p_holm = 0.1865`). **However, on the direct `2×2` contrast, parallel `(k→f, t→p)` beats crossed `(k→p, t→f)` on all 3 metrics** (`T1b +0.6779 vs +0.3843`, `100.0%` bootstrap; `T1c 0.0975 vs 0.0841`, `99.67%` bootstrap; replicating on `RF1b` `100%`/`99.7%` and `GC2a` `100%`/`91.0%`), and exploratory benched gallows (`ckh→cfh` vs `cth→cph`) reaches `T1b = +0.8444` (`p = 0.0040`) and `T1c = 0.2749` (`z = +4.82`, `p = 0.0020`). | **`NOT SUPPORTED` at the primary 5-test Holm threshold (`p_holm = 0.1756`), though parallel `(k→f, t→p)` reliably beats crossed `(k→p, t→f)` (`100%` / `99.7%` bootstrap) and benched `(ckh→cfh, cth→cph)` shows strong exploratory stem-swap coupling (`p = 0.002`).** |
| **H2 (`T2a, T2b` + `T4`):** Closing-hook glyphs (`n, l, r, y, m`) act as deterministic run/word terminators (`n/l` for `i`-runs, `r/y` for `e`-runs) | `T2a`: `86.86%` of `i`-runs terminate in `{n,l}` (`97.43%` incl. `r/m`) and `29.78%` of `e`-runs terminate in `{r,y}` (combined `0.5832` vs null `0.0877 ± 0.1407`, `z = +3.52`, `p_emp = 0.0150`, `p_holm = 0.0750`; replicates on `RF1b` `0.5734`, `z = +4.30`, `p_emp = 0.0060`). `T2b`: lossless 17-glyph stroke map boundary `F1 = 0.8640` (`gain = +0.1778` over 500 random tuple permutations `0.6862 ± 0.1502`, `p_emp = 0.0439`, `p_holm = 0.1756`; `h2 = 1.9015` vs `2.0356 ± 0.0747`, `p_emp = 0.0319`), far exceeding lossless 17-letter Latin (`F1 = 0.2452`, `gain = +0.0760`, `p = 0.6915`) and Italian (`F1 = 0.0000`). In `T4`, stripping H2 (`n/l→i, r/y→e`) collapses word-boundary `F1` from `0.8640` to `0.1173` (`-0.7467`, `-9.17 SD` vs random 3-pair merges). | **`PARTIALLY SUPPORTED / HOLDS WITH CAVEATS` (`T2a` `z = +3.52`, `p_emp = 0.0150`, `p_holm = 0.0750` & `T4` H2 strip collapses boundary `F1` `0.8640 → 0.1173`; `T2b` `F1` gain `+0.1778` exceeds lossless Latin/Italian `+0.0760..+0.0000` at raw `p = 0.0439` but misses 5-test Holm `0.1756`).** |
| **H3 (`T3`):** 100%-blind single-glyph Voynich shape inventory has higher stroke economy than ordinary medieval cursive hands | At locked `K = 6`, all 5 Voynich scribe hands (`bits_saved = -3.5354` to `-1.1085 bits/glyph`, `top2_coverage = 0.4859` to `0.5253`) sit squarely inside the 12 pre-1500 medieval negative controls (`bits_saved = -2.3610 ± 2.3069`, `top2 = 0.4927 ± 0.0407`; all `p_emp ≥ 0.3077`). Compositional positive controls average `+1.7494 bits/glyph` (`+1.782 SD` above medieval negative mean, just below the `+2.0 SD` gate). | **`CONSISTENT WITH ORDINARY MEDIEVAL CURSIVE DUCTUS` (`0/5` Voynich hands exceed the pre-1500 paleographic baseline).** |
| **Wave-3 Proposal B:** Cross-section divergence is localized to post-gallows middle slots while outer word chassis (`C/I/G` skeleton) is shared | Collapsing EVA into 3 stroke families (`C, I, G`) raises mean pairwise section cosine across all 21 section pairs from `0.3821` to `0.9013` (and lowers JSD from `0.4616` to `0.1174`), but 1,000 frequency-matched random 3-way partitions achieve `0.8657 ± 0.0309` (`z = +1.15`, `p_emp = 0.1339`). **However, within fixed skeleton words (`CGCCC`, `n = 2,093`), cross-section TVD concentrates sharply in post-gallows middle Slot 4 (`0.3317`) and Slot 3 (`0.1922`) vs opener Slot 1 (`0.1176`), gallows Slot 2 (`0.1101`), and closer Slot 5 (`0.1597`) across `500/500` (`100.0%`, `p = 0.0000`) bootstrap resamples.** | **`SLOT LOCALIZATION SUPPORTED; GLOBAL 3-WAY COLLAPSE EXPLAINED BY BUCKET MERGING` (Slots 3–4 post-gallows middle concentrates cross-section TVD at `p = 0.0000`, while global 3-bucket cosine `0.9013` sits `1.15 SD` inside random 3-way partitions).** |

---

## 2. Primary 5-Test Holm Family & Control Verification

All five primary text tests (`T1a, T1b, T1c, T2a, T2b`) were evaluated on the held-out `10b` EVAL half (`99` pages, `16,995` words) and corrected together as a single Holm–Bonferroni family of 5 tests (`alpha = 0.05`):

| Rank | Test ID | Metric on `10b` EVAL | Observed | Null Mean ± SD | `z`-score | Raw `p_emp` | 5-Test `p_holm` |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | **`T2a_run_termination`** | Mean run-termination concentration (`i`-runs `→ {n,l}`, `e`-runs `→ {r,y}`) | **`0.5832`** | `0.0877 ± 0.1407` | **`+3.522`** | **`0.0150`** | **`0.0750`** |
| 2 | **`T2b_stroke_map_f1`** | Boundary `F1` under lossless 17-glyph stroke-tuple transcription | **`0.8640`** | `0.6862 ± 0.1502` | **`+1.184`** | **`0.0439`** | `0.1756` |
| 3 | **`T1b_slot2_log_odds_r`** | Pearson `r` of `(f/k)` vs `(p/t)` log-odds across right-context classes `{o,a,e,y,ch,sh,i,OTHER}` | **`+0.6779`** | `+0.0890 ± 0.3612` | **`+1.630`** | **`0.0585`** | `0.1756` |
| 4 | **`T1a_pos_shift_cosine`** | Cosine similarity of 6-D positional-shift vectors `Δ(k→f)` and `Δ(t→p)` | **`+0.9021`** | `+0.0443 ± 0.5499` | **`+1.560`** | **`0.0640`** | `0.1756` |
| 5 | **`T1c_stem_swap_rate`** | Stem-swap partner share (`f`-words with `k`-partner, `p`-words with `t`-partner) | **`0.0975`** | `0.0691 ± 0.0375` | **`+0.757`** | `0.1865` | `0.1865` |

### Positive & Negative Controls for T1 and T2
- **T1 Positive Control (Planted 30% line/paragraph-initial modifier `t→t_mod, c→c_mod` on `latin_bede` and `italian_dante`):**
  - `latin_bede`: `T1a = +0.8318` (`p_emp = 0.0785`), `T1b = +0.9614` (`p_emp = 0.0020`), `T1c = 0.4337` (`p_emp = 0.0020`).
  - `italian_dante`: `T1a = +0.9964` (`p_emp = 0.0020`), `T1b = +0.9854` (`p_emp = 0.0020`), `T1c = 0.4368` (`p_emp = 0.0020`).
- **T1 Negative Control (200 frequency-matched non-gallows quads on `latin_bede`):**
  - False-positive rates at `p < 0.05`: `T1a = 0.000` (mean `+0.1717 ± 0.6594`), `T1b = 0.015` (mean `-0.0157 ± 0.5621`), `T1c = 0.070` (mean `0.0784 ± 0.0566`).
- **T2b Methodological Fix Verification (Lossless 17-letter vs Lossy 10-letter Latin/Italian Minim Map):**
  - Under the draft's lossy 10-letter map (`i, u, n, m, r, c, e, o, a, s`, where `5/10` letters collided on `'i'`, `('i','i')`, `'o'`), `latin_bede` collapsed to `F1 = 0.0000`, `h2 = 1.6626` and `italian_dante` collapsed to `F1 = 0.2300`, `h2 = 1.5471` purely from lossy many-to-one collision.
  - Under the repaired **100% lossless, cardinality-matched 17-letter** minim+hook+stem+crossbar+loop map (`17/17` unique tuples on both controls):
    - `latin_bede`: lossless `F1 = 0.2452` vs random tuple permutations `0.1691 ± 0.2143` (`gain = +0.0760`, `p_emp = 0.6915`; `h2 = 2.3877` vs random `2.3694 ± 0.0365`).
    - `italian_dante`: lossless `F1 = 0.0000` vs random tuple permutations `0.1930 ± 0.2314` (`gain = +0.0000`, `p_emp = 1.0000`; `h2 = 2.1370` vs random `2.1869 ± 0.0458`).
  - Thus, even when Latin and Italian are given a 100% lossless 17-letter stroke-primitive map, their stroke-tuple word-boundary predictability (`F1 = 0.2452` and `0.0000`, gains `+0.0760` and `+0.0000`) stays far below Voynich's **`F1 = 0.8640`** (`gain = +0.1778`, `p_emp = 0.0439`).

---

## 3. T1 Detailed Results: `2×2` Gallows Factorial (`k/f` vs `t/p`) & Benched Gallows (`ckh/cfh` vs `cth/cph`)

### 3.1 Parallel `(k→f, t→p)` vs Crossed `(k→p, t→f)` Contrast Across Transliterations and Strata
Because all four simple gallows share a strong paragraph-initial and line-initial positional profile, any 4-tuple drawn from their frequency band shows elevated positional correlation under random pairing. The direct `2×2` factorial contrast compares the **parallel** loop-preserving leg shift `Δ(k→f)` vs `Δ(t→p)` against the **crossed** loop-swapping pairing `Δ(k→p)` vs `Δ(t→f)` across `300` bifolium-blocked bootstrap resamples:

| Corpus / Stratum | Words | `T1a` Parallel vs Crossed (`Diff`) | `T1b` Parallel vs Crossed (`Diff`, Bootstrap `% > 0`) | `T1c` Parallel vs Crossed (`Diff`, Bootstrap `% > 0`) |
|---|---:|---|---:|---:|
| **`10b` EVAL (Primary)** | `16,995` | `+0.9021` vs `+0.8401` (`+0.0620`, `72.7%`) | **`+0.6779` vs `+0.3843` (`+0.2936`, `100.0%`)** | **`0.0975` vs `0.0841` (`+0.0134`, `99.7%`)** |
| **`RF1b-e` EVAL** | `17,050` | `+0.9082` vs `+0.8623` (`+0.0460`, `62.7%`) | **`+0.6540` vs `+0.3802` (`+0.2738`, `100.0%`)** | **`0.0980` vs `0.0825` (`+0.0156`, `99.7%`)** |
| **`GC2a-n` (v101) EVAL** | `18,364` | `+0.9615` vs `+0.9557` (`+0.0058`, `51.0%`) | **`+0.6194` vs `+0.1837` (`+0.4357`, `100.0%`)** | **`0.1135` vs `0.0985` (`+0.0149`, `91.0%`)** |
| `10b` EVAL — `Currier A` | `4,384` | `+0.8699` vs `+0.6429` (`+0.2270`) | `+0.6251` vs `+0.4715` (`+0.1536`) | `0.1112` vs `0.0725` (`+0.0387`) |
| `10b` EVAL — `Currier B` | `12,611` | `+0.9278` vs `+0.8966` (`+0.0312`) | `+0.6531` vs `+0.2193` (`+0.4337`) | `0.0928` vs `0.0867` (`+0.0061`) |
| `10b` EVAL — `Paragraph Line 1` | `1,665` | `+0.7248` vs `+0.2638` (`+0.4610`) | `+0.3413` vs `+0.1859` (`+0.1554`) | `0.1119` vs `0.1149` (`-0.0030`) |
| `10b` EVAL — `Paragraph Body` | `13,903` | `+0.8342` vs `+0.7601` (`+0.0741`) | `+0.5877` vs `+0.2896` (`+0.2981`) | `0.0940` vs `0.0680` (`+0.0260`) |
| **Exploratory: Benched (`ckh→cfh` vs `cth→cph`)** | `16,995` | `+0.2662` vs `+0.2283` (`+0.0378`, `54.7%`) | **`+0.8444` vs `+0.1704` (`+0.6740`, `99.7%`, `p_emp = 0.0040`)** | **`0.2749` vs `0.2188` (`+0.0561`, `79.7%`, `z = +4.82`, `p_emp = 0.0020`)** |

**Interpretation of T1:**
1. Against the 500-draw random 4-tuple null, simple gallows `(k→f, t→p)` achieve `p_emp = 0.0585` (`T1b`) and `p_emp = 0.0640` (`T1a`), missing the 5-test Holm threshold (`p_holm = 0.1756`).
2. However, when tested directly against the crossed pairing `(k→p, t→f)`, the parallel loop-preserving contrast `(k→f, t→p)` wins in **`100.0%` (`300/300`)** of bifolium bootstrap resamples on right-context log-odds (`T1b = +0.6779` vs `+0.3843`) and **`99.67%` (`299/300`)** on stem-swap partner rate (`T1c = 0.0975` vs `0.0841`), and this superiority holds inside both `Paragraph Line 1` (`T1a = +0.7248` vs `+0.2638`) and `Paragraph Body` (`T1b = +0.5877` vs `+0.2896`, `T1c = 0.0940` vs `0.0680`).
3. On the exploratory benched gallows (`ckh→cfh` vs `cth→cph`), where the `c_h` bench anchors the word-internal frame (`ckh=391, cfh=22, cth=215, cph=37`), right-context log-odds correlation reaches **`T1b = +0.8444` (`p_emp = 0.0040`)** and stem-swap partner share reaches **`T1c = 0.2749` (`z = +4.819`, `p_emp = 0.0020`)**.

---

## 4. T2 & T4 Detailed Results: Closing-Hook Terminators (`n, l, r, y, m`) & Modifier Stripping

### 4.1 `T2a`: Run-Termination Asymmetry (`i`-runs vs `e`-runs)
In `10b` EVAL (`16,995` words):
- **`i`-runs (`i, ii, iii, iiii`, `n = 2,177`):**
  - Followed by **`{n, l}`** in **`86.86%`** (`0.8686`) of tokens (and **`97.43%`** when including `{n, l, r, m}`).
  - Followed by **`{r, y}`** in **`10.01%`** (`0.1001`) of tokens.
- **`e`-runs (`e, ee, eee`, `n = 5,041`):**
  - Followed by **`{r, y}`** in **`29.78%`** (`0.2978`) of tokens (with another `41.58%` followed by `d`, e.g., `edy / eedy`).
  - Followed by **`{n, l}`** in only **`0.91%`** (`0.0091`) of tokens.
- **Combined termination concentration:** **`0.5832`** vs 200 frequency-matched non-overlap permutation draws **`0.0877 ± 0.1407`** (`z = +3.522`, `p_emp = 0.0150`, `p_holm = 0.0750`). On `RF1b-e` EVAL, `T2a` reaches **`0.5734`** vs null **`0.0731 ± 0.1165`** (`z = +4.295`, `p_emp = 0.0060`).

### 4.2 `T4`: Modifier-Stripping Text Compression & Boundary Predictability
We compared four variants on `10b` EVAL against `200` frequency-matched random 3-pair merge nulls:

| Variant | `h2` (bits/unit) | `Δh2` vs Raw | Type/Token Ratio (`TTR`) | Word-Boundary `F1` | `ΔF1` vs Raw | Next-Word Cond. Entropy Lift (`nwce_lift`) |
|---|---:|---:|---:|---:|---:|---:|
| **Baseline (`10b` EVAL)** | `2.2925` | `0.0000` | `0.2503` | **`0.8640`** | `0.0000` | `-0.1476` |
| **Strip H1 (`f→k, p→t, sh→ch`)** | `2.2228` | `-0.0697` | `0.2295` | **`0.8640`** | **`0.0000`** | `-0.1669` (`Δ = -0.0193`) |
| **Strip H2 (`n/l→i, r/y→e`)** | `2.3718` | `+0.0793` | `0.2194` | **`0.1173`** | **`-0.7467` (`-9.17 SD`)** | `-0.2030` (`Δ = -0.0554`) |
| **Strip H1 + H2 (`f→k, p→t, sh→ch, n/l→i, r/y→e`)** | `2.2757` | `-0.0169` | `0.2002` | **`0.1173`** | **`-0.7467`** | `-0.2286` (`Δ = -0.0810`) |
| *Random 3-Pair Merge Null (`200` draws)* | — | `-0.1755 ± 0.0725` | `-0.0177 ± 0.0101` | — | `-0.0529 ± 0.0757` | `-0.0145 ± 0.0085` |

**Key Structural Contrast (`T4`):**
- Stripping **H1** (`f→k, p→t, sh→ch`) leaves word-boundary predictability **completely intact** (`F1 = 0.8640 → 0.8640`, `ΔF1 = 0.0000`), showing that curved gallows legs and bench plumes carry zero word-boundary signal.
- Stripping **H2** (`n/l→i, r/y→e`) **destroys word-boundary predictability** (`F1 = 0.8640 → 0.1173`, `ΔF1 = -0.7467`, `-9.17 SD` below random 3-pair merges `-0.0529 ± 0.0757`) and raises conditional character entropy (`Δh2 = +0.0793`), confirming that the closing hooks on `{n, l, r, y}` are the primary carriers of word-final closure in Voynich text.

---

## 5. T3 Detailed Results: 100%-Blind Compound-Free Shape-Side Stroke Economy

To prevent circularity from compound EVA transcriptions (`ch, sh, ckh, cth, cph, cfh, qo, ii, iii, iiii`), T3 evaluates **only single-glyph outlines** (`18–20` single glyphs per Voynich scribe hand from `results95/font_v3/masters.json`), decomposed by a 100%-blind skeleton junction/curvature segmenter (`skeleton_to_stroke_segments`) and scored by an MDL `K`-primitive Gaussian dictionary solver at **locked `K = 6`** (with sensitivity across `K ∈ {4, 6, 8}`).

| Inventory Group / Hand | Single Glyphs (`N`) | Stroke Segments | Locked `K = 6` Bits Saved / Glyph | `z` vs Medieval Null (`p_emp`) | Locked `K = 6` Top-2 Ink Coverage | `z` vs Medieval Null (`p_emp`) | `K = 4` / `K = 8` Bits Saved |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Pre-1500 Medieval Negative Controls (`N = 12` mean ± SD)** | `18–31` | `83–153` | **`-2.3610 ± 2.3069`** | — | **`0.4927 ± 0.0407`** | — | `-1.19 / -4.83` |
| — `LJS174_Prague_1401_Bastarda` | `19` | `124` | `+0.9854` | — | `0.4533` | — | `+1.96 / -1.66` |
| — `Lavinde1379_k02..k24` (`5` hands range) | `18–21` | `83–122` | `-5.7929 .. +1.2812` | — | `0.4835 .. 0.5665` | — | — |
| — `Gothic_Textura/Fraktur` (`6` hands range) | `26–31` | `124–153` | `-3.8021 .. -1.4912` | — | `0.4408 .. 0.5313` | — | — |
| **Compositional Positive Controls (`N = 3` mean)** | `24` | `93–153` | **`+1.7494`** (`+1.782 SD`) | — | **`0.5335`** | — | `+2.84 / +0.43` |
| — `Cistercian_Compositional_Numerals` | `24` | `153` | **`+3.8403`** | — | `0.5621` | — | `+4.31 / +2.68` |
| — `Handwritten_Bastarda_Base_Plus_Modifier_24` | `24` | `110` | **`+1.0484`** | — | `0.5177` | — | `+2.28 / -0.58` |
| — `Featural_Stroke_Modifier_Script_24` | `24` | `93` | **`+0.3595`** | — | `0.5207` | — | `+1.94 / -0.82` |
| **`Voynich_Hand1`** | `20` | `84` | **`-3.5354`** | `-0.509` (`0.7692`) | **`0.4986`** | `+0.145` (`0.4615`) | `-2.13 / -5.97` |
| **`Voynich_Hand2`** | `19` | `102` | **`-1.1085`** | `+0.543` (`0.3077`) | **`0.5067`** | `+0.344` (`0.3846`) | `+0.26 / -3.65` |
| **`Voynich_Hand3`** | `19` | `92` | **`-1.8778`** | `+0.209` (`0.4615`) | **`0.5253`** | `+0.801` (`0.3077`) | `-0.56 / -4.75` |
| **`Voynich_Hand4`** | `18` | `82` | **`-2.3382`** | `+0.010` (`0.6154`) | **`0.4859`** | `-0.167` (`0.6154`) | `-1.10 / -5.42` |
| **`Voynich_Hand5`** | `19` | `85` | **`-3.3091`** | `-0.411` (`0.7692`) | **`0.5112`** | `+0.455` (`0.3077`) | `-1.82 / -5.91` |
| **`Voynich_Unified_v3`** | `20` | `94` | **`-2.0566`** | `+0.132` (`0.5385`) | **`0.4950`** | `+0.056` (`0.4615`) | `-0.74 / -4.34` |

**Interpretation of T3:** Once multi-character EVA ligatures (`ch, sh, ckh, cth, cph, cfh, qo, ii..iiii`) are excluded and the segmentation is run blind on single glyph shapes, **Voynich Hands 1–5 have virtually identical stroke-primitive reuse to ordinary pre-1500 Bastarda, Lavinde cipher, and Gothic bookhands** (`mean -2.43 bits/glyph` and `0.506` top-2 primitive ink share vs medieval `-2.36 ± 2.31 bits/glyph` and `0.493 ± 0.041` top-2 share). The visual impression of unusual stroke economy in Voynich comes from **how its glyphs combine sequentially inside words**, not from an abnormally small sub-glyph stroke kit inside isolated single-letter outlines.

---

## 6. Wave-3 Proposal B: Shared Outer Chassis (`C/I/G`) + Swapped Post-Gallows Middle Across Sections

To test the project owner's hypothesis ([project hypothesis, see Research Questions in the ledger]), we measured cross-section word distributions across all **7 manuscript sections** (`herbal_A`, `herbal_B`, `pharmaceutical`, `biological`, `cosmological`, `stars`, `text_only`; `21` section pairs on full `10b`, `35,070` words):

### 6.1 Global 3-Bucket (`C/I/G`) Collapse vs 1,000 Frequency-Matched Random 3-Way Partitions
1. **Raw EVA Words (`21` section pairs):**
   - Mean pairwise cosine similarity = **`0.3821`** (min `0.1536`, max `0.7885`), mean JSD = **`0.4616`**.
   - Most divergent pair: `herbal_A ↔ biological` (cosine **`0.1536`**, JSD **`0.6194`**).
2. **3-Family Stroke-Skeleton Collapse (`C` curves `{c,e,o,a,d,s,g,y,r,ch,sh}`, `I` minims `{i,n,m,l}`, `G` gallows/ascenders `{k,t,p,f,q}`):**
   - Mean pairwise cosine jumps to **`0.9013`** (min `0.7336`, max `0.9739`), mean JSD drops to **`0.1174`**.
   - `herbal_A ↔ biological` jumps from **`0.1536` → `0.7336`** (JSD `0.6194 → 0.1959`); `biological ↔ stars` reaches **`0.9613`** (JSD `0.0781`); `herbal_B ↔ text_only` reaches **`0.9739`** (JSD `0.0675`).
3. **Random 3-Way Partition Null (`1,000` frequency-matched random 3-bucket partitions of the EVA alphabet):**
   - Null mean pairwise cosine = **`0.8657 ± 0.0309`** (`real = 0.9013`, `z = +1.151`, `p_emp = 0.1339`).
   - Null mean pairwise JSD = **`0.1325 ± 0.0194`** (`real = 0.1174`, `z = -0.782`, `p_emp = 0.2268`).
   - **Finding:** Although the `C/I/G` stroke partition sits `1.15 SD` above the random 3-bucket mean (`0.9013` vs `0.8657`), the bulk of the jump from `0.3821` to `~0.87–0.90` is a mathematical consequence of collapsing a 20+ glyph alphabet into 3 broad, frequency-balanced classes (which guarantees that word-length distributions dominate the skeleton histogram).

### 6.2 Slot-Level Localization of Cross-Section Divergence Inside Top Skeletons (`CGCCC`, `CGCCCC`, `CCCC`, `CGCC`, `CCCCC`)
When we hold the word's `C/I/G` skeleton fixed and measure the mean pairwise Total Variation Distance (`TVD`) of the exact EVA glyph distribution at **each character slot** across all 7 manuscript sections, the project owner's middle-characters prediction holds sharply:

| Fixed `C/I/G` Skeleton | Matching Tokens (`10b`) | Sections (`≥15` tokens) | Slot 1 TVD (Opener) | Slot 2 TVD (Gallows / Core) | **Slot 3 TVD (Middle 1)** | **Slot 4 TVD (Middle 2)** | Slot 5 TVD (Closer / Penult) | Slot 6 TVD (Closer) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`CGCCC`** (e.g. `chedy, shedy, qokeey, qokedy`) | `2,093` | `7/7` | `0.1176` | `0.1101` | **`0.1922`** | **`0.3317`** | `0.1597` | — |
| **`CGCCCC`** (e.g. `qokeedy, qokchedy`) | `1,206` | `7/7` | `0.1485` | `0.1372` | `0.1863` | **`0.2842`** | **`0.2683`** | `0.1655` |
| **`CCCC`** (e.g. `ched, shed,达/chol-like`) | `2,626` | `7/7` | `0.1917` | `0.1882` | **`0.2938`** | `0.1821` | — | — |
| **`CGCC`** (e.g. `qoky, qoke,okey`) | `1,528` | `7/7` | `0.1168` | `0.1642` | **`0.3576`** | `0.2126` | — | — |
| **`CCCCC`** | `854` | `7/7` | `0.2154` | `0.2143` | `0.2312` | **`0.2547`** | `0.1936` | — |

- **Page-Bootstrap Test on `CGCCC` (`500` resamples):** Across **`500/500` (`100.0%`, `p = 0.0000`)** page-bootstrap resamples, the post-gallows middle slots (`max(Slot 3, Slot 4) = 0.3317`) have strictly higher cross-section TVD than both the word-initial opener slot (`Slot 1 = 0.1176`) and the word-final closer slot (`Slot 5 = 0.1597`).
- Specifically, in `CGCCC`, Slot 1 (`q` / `o`) and Slot 2 (the gallows/bench core) are highly stable across sections (`TVD = 0.1101–0.1176`), and Slot 5 (`y` / `r` closer) is also relatively stable (`TVD = 0.1597`), whereas **Slot 4** (the pre-final vowel/curve slot where `e`-depth and `d`-insertion switch, e.g., `qokeey` vs `qokedy` vs `qokchy`) carries **`TVD = 0.3317`** — nearly **3×** the divergence of the outer chassis.
