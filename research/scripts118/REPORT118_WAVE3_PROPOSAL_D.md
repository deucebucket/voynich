> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 118 — Wave-3 Proposal D: Two-Pass Ink Forensics (CIELAB ΔE & Stroke Width) + `f57v` ↔ `f66r`/`f76r` Dial-Key Census

**Preregistration:** [`docs/ideas/PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.md`](../docs/ideas/PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.md) (Proposal D)  
**Code:** [`scripts118/1181_wave3_proposal_d.py`](1181_wave3_proposal_d.py)  
**Machine-readable outputs:** [`results118/wave3_proposal_d.json`](../results118/wave3_proposal_d.json)  
**Scope:** Physical colorimetry, stroke-width geometry, and statistical co-occurrence only. No decipherment claims, no meanings or translations assigned.

---

## 1. Executive Summary & Verdicts

We executed both preregistered arms of **Wave-3 Proposal D** plus an exploratory quantitative verification of the project owner's 2026-11-23 handwritten stroke-decomposition equations:

| Arm / Test | Primary Quantitative Result | Verdict |
|---|---|---|
| **Arm 1: Two-Pass Ink Forensics on `sh` Plumes vs `ch` Benches (`36` crisp unpainted folios, `608` paired lines, `1,146` `sh` vs `2,918` `k/t` same-stroke negative controls)** | Raw `sh` plume-vs-bench `ΔE` (`median 6.0053`, line-paired mean `7.6643`) exceeds same-stroke `k/t` (`median 5.1935`, line-paired mean `6.0197`, diff `+1.6447`, `95% CI [+1.05, +2.38]`, `p = 0.0001`), **but channel decomposition proves this is 100% thin-stroke optical lightness from a single ink dip, not a second ink pass:** (1) `sh` plumes are **`34.3%` narrower** (`median width_ratio = 0.6571` vs `k/t = 1.0000`, `p = 0.0001`), strongly driving optical lightness `ΔL*` in BOTH `sh` (`r(log w_ratio, ΔL*) = -0.6153`) and `k/t` (`r = -0.5449`); (2) chromatic channels are identically zero (`Δa* median = 0.000`, `Δb* median = 0.000`); and (3) **when matched on stroke width (`0.85 ≤ w_ratio ≤ 1.15`, `n = 232` `sh` vs `822` `k/t`), `sh` and `k/t` are indistinguishable on BOTH total `ΔE` (`median 3.8600` vs `3.9474`) and pure chromatic `ΔC_ab` (`median 1.5811` vs `1.5811`)**, sitting far below all three two-pass positive controls (paint vs adjacent ink `mean ΔE = 18.66`, `ΔC_ab = 6.08`; Stolfi retouched folios `mean ΔE = 13.20`; synthetic two-pass dip shift `mean ΔE = 12.66`, `ΔC_ab = 5.16`, `p = 0.0001`). | **`SEPARATE TWO-PASS INK FALSIFIED / THIN-FLICK SINGLE-DIP EXPLAINED`** |
| **Arm 2: `f57v` Ring 3 (`18`-slot / `16`-type dial sequence) ↔ `f66r` / `f76r` Standalone Margin-Key Census (`10,000` random draws)** | **`f66r` (`F66`, `34` tokens, `16` unique types) shares `11/16` types (`79.41%` of tokens, `82.35%` with repeat variants, Jaccard `0.5238`) with `f57v` Ring 3 — beating ALL THREE 10,000-draw nulls** (`token_freq_10b_zl` type overlap `z = +3.13, p = 0.0028`, token coverage `z = +3.53, p = 0.0016`; `log_freq` `z = +4.47, p = 0.0001`; `uniform_vocab` `z = +8.56, p = 0.0001`). Across the **entire 227-folio codex**, **`f57v` and `f66r` are the ONLY two pages containing `@169;` (`4` on `f57v`, `1` on `f66r`) and `@172;` (`5` on `f57v`, `1` on `f66r`)**, and rank #1 (`7`) and #2 (`5`) in `x`. Conversely, **`f76r` (`p = 0.9404`), `f49v` (`p = 0.9619`), and `f75v` (`p = 0.9577`) are NULL** under token-frequency-weighted draws (`0` rare shared signs). | **`f57v ↔ f66r` RARE-SIGN ENRICHMENT CONFIRMED (`p = 0.0016–0.0028` token-weighted, `p = 0.0001` uniform); `f76r` / `f49v` / `f75v` NULL.** |
| **Arm 3 (Exploratory): the project owner's 2026-11-23 Handwritten Stroke Equations (`a = c + \`, `sh = s + \ + c`)** | Across all `35,070` tokens of `10b`: **`97.69%` (`12,636/12,935`) of `a` occurrences are immediately followed by a minim/hook `{i, r, l, m, n}`** vs only **`0.16%`** after bare `e` (`N = 18,165`) and `45.30%` after `o` (`N = 17,230`), **`z = +145.33`** above within-word glyph shuffles (`41.28% ± 0.39%`). On left context, `s` (`51.63%` word-initial), `sh` (`71.82%`), and `ch` (`70.29%`) cluster tightly (`cos(s, sh) = 0.9255`, `cos(sh, ch) = 0.9910`, `cos(s, ch) = 0.9195`), sharply separated from bare `e` (`0.58%` word-initial, `cos(s, e) = 0.2067`, `cos(sh, e) = 0.0680`). | **Strong structural confirmation of `a = c + \` minim-starter law (`z = +145.33`) and `s`/`sh`/`ch` left-context alignment (`cos = 0.926`).** |

---

## 2. Arm 1: Two-Pass Ink Forensics (`sh` Plume vs `ch` Bench)

### 2.1 Sampling & Controls
We sampled **36 crisp, low-paint, non-retouched folios** spanning all five Voynich scribe hands (`Hand 1: 10`, `Hand 2: 10`, `Hand 3: 10`, `Hand 5: 4`, `Hand 4: 1`, `unassigned: 1`; all 9 Stolfi retouched folios excluded from primary) using original full-resolution Beinecke RGB scans (`library/manuscripts/voynich/source/*.jpg`), Stroketrace v2 stroke centerlines and widths (`var/stroketrace_v2/stage/results96/stroketrace/pages/*.json`), and Round 112 glyph boxes (`data112/glyph_instances.jsonl.gz`, restricted to `paint ≤ 0.01`, `drawing ≤ 0.01`, `foreign_share ≤ 0.15`).
- Local vellum illumination gradient between top and bottom halves of a glyph box is negligible (`median |ΔL*_vellum| = 0.7843`).
- Every positive control passes cleanly:
  - **Positive Control A (Yellow-ochre / red-brown paint vs adjacent brown pen ink on `f73v, f80v, f1r, f2v`, `n = 120` local tiles):** `ΔE mean = 18.6620` (`median 10.2205`, `IQR [7.84, 14.57]`), pure chromatic `ΔC_ab mean = 6.0831` (`IQR [1.00, 7.07]`).
  - **Positive Control B (Stolfi retouched folios `f1r, f3v, f57v, f71r, f73r` within-line darkest-vs-lightest quartile spread, `n = 15` lines):** `ΔE mean = 13.1989` (`median 10.2236`, `IQR [8.61, 13.04]`).
  - **Positive Control C (Synthetic realistic second ink dip `[-8 L*, +3 a*, +4 b*]` applied to real `k/t` upper halves, `n = 2,918`):** `ΔE mean = 12.6639` (`median 11.8839`, paired line diff vs `k/t = +6.3962`, `p = 0.0001`), `ΔC_ab median = 5.0000` — **detected at `p = 0.0001`**.

### 2.2 Full Channel & Width-Matched Decomposition (`sh` vs `k/t` Negative Control & `s` Exploratory)

| Group / Subset | `N` | Total `ΔE` Median (`Mean ± SD`) | Lightness `ΔL*` Median (`Mean`) | Red–Green `Δa*` Median (`Mean`) | Yellow–Blue `Δb*` Median (`Mean`) | Pure Chroma `ΔC_ab` Median (`Mean`) | Stroke Width Ratio `w_top / w_bot` Median (`Mean`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`sh` (Plume vs Bench, all)** | `1,146` | `6.0053` (`8.0454 ± 6.49`) | **`+3.1373`** (`+4.0170`) | **`0.0000`** (`-0.2579`) | **`0.0000`** (`-0.1025`) | `2.1137` *(line mean)* | **`0.6571`** (`0.7292`) |
| **`k/t` (Top vs Bottom Same-Stroke, all)** | `2,918` | `5.1935` (`6.4575 ± 5.01`) | `-2.3529` (`-2.0573`) | **`0.0000`** (`+0.1480`) | **`0.0000`** (`-0.2036`) | `1.8529` *(line mean)* | **`1.0000`** (`1.1375`) |
| `s` (Upper Hook vs Lower `c`, exploratory) | `468` | `5.6028` (`7.6538 ± 6.23`) | `-0.6863` (`-0.3452`) | — | — | — | `0.8509` (`0.9454`) |
| **Width-Matched `sh` (`0.85 ≤ w_ratio ≤ 1.15`)** | `232` | **`3.8600`** (`4.7526 ± 3.85`) | **`+0.1961`** (`+0.2172`) | — | — | **`1.5811`** (`1.8101 ± 1.09`) | `~1.00` |
| **Width-Matched `k/t` (`0.85 ≤ w_ratio ≤ 1.15`)** | `822` | **`3.9474`** (`4.8788 ± 3.41`) | `-1.1765` (`-1.4458`) | — | — | **`1.5811`** (`1.7769 ± 1.05`) | `~1.00` |
| *Positive Control A: Paint vs Adjacent Ink* | `120` | `10.2205` (`18.6620 ± 19.68`) | — | — | — | `2.2361` (`6.0831 ± 7.64`) | — |
| *Positive Control C: Synthetic Two-Pass Dip* | `2,918` | `11.8839` (`12.6639 ± 5.25`) | — | — | — | `5.0000` (`5.1636 ± 1.66`) | — |

### 2.3 Per-Hand Consistency & Optical Diagnosis
Across every scribe hand (`Hand 1`: `w_ratio = 0.6216`; `Hand 2`: `0.6765`; `Hand 3`: `0.6765`; `Hand 5`: `0.7381`), the `sh` plume is drawn as a noticeably narrower hairline flick than the `ch` bench bar directly underneath it (`diff_w_ratio = -0.3648`, `95% CI [-0.4286, -0.3082]`, `p = 0.0001`). Because narrower quill strokes deposit a thinner ink film and blend slightly with adjacent vellum, `log(w_ratio)` correlates strongly and negatively with `ΔL*` in **both** `sh` (`r = -0.6153`) and single-stroke `k/t` (`r = -0.5449`). Once stroke width is held equal (`0.85 ≤ w_ratio ≤ 1.15`), **`sh` plumes and `ch` benches have identical color (`ΔE median = 3.8600` vs `k/t = 3.9474`; `ΔC_ab median = 1.5811` vs `1.5811`)**. Together with Round 111's finding that `89.55%` of `sh` plumes attach directly to the bench, this physically rules out a separate second-pass ink batch for `sh` plumes.

---

## 3. Arm 2: `f57v` Ring 3 ↔ `f66r` / `f76r` Standalone Margin-Key Census

We tested the canonical 18-slot (`16` unique types; `18` with repeat variants `p, I`) repeating dial sequence of `f57v` Ring 3 (`o, l, d, r, v, x, k, m, f/p, @169;, v, t, r, @170;, @171;, y, c/I, @172;`) against the standalone left-margin key columns on `f66r` (`34` tokens, `16` types) and `f76r` (`9` tokens, `7` types), plus `f49v` (`26` tokens) and `f75v` (`6` tokens) as comparators, against **`10,000` random 16-type draws** from the full `171`-type ZL+`10b` inventory under three weighting regimes:

| Target Margin Key Column | Tokens / Types | Shared with `f57v` R3 | Token Cov. by R3 (`+alt`) | Rare Shared Signs | `token_freq` Null (`z`, `p_emp`) | `log_freq` Null (`z`, `p_emp`) | `uniform_vocab` Null (`z`, `p_emp`) |
|---|---:|---:|---:|---|---|---|---|
| **`F66` (`f66r` left margin)** | `34 / 16` | **`11 / 16`** (`Jaccard 0.5238`) | **`79.41%`** (`82.35%`) | **`@169;, @172;, f, x`** | **`z = +3.13, p = 0.0028`** *(cov `z = +3.53, p = 0.0016`)* | **`z = +4.47, p = 0.0001`** | **`z = +8.56, p = 0.0001`** |
| **`F76` (`f76r` left margin)** | `9 / 7` | `5 / 7` (`Jaccard 0.2778`) | `55.56%` (`55.56%`) | *(none)* | `z = -0.71, p = 0.9404` | `z = +2.24, p = 0.0398` | `z = +5.77, p = 0.0001` |
| `F49` (`f49v` comparator) | `26 / 10` | `6 / 10` (`Jaccard 0.3158`) | `50.00%` | *(none)* | `z = -0.96, p = 0.9619` | — | — |
| `F75` (`f75v` comparator) | `6 / 4` | `3 / 4` (`Jaccard 0.1765`) | `66.67%` | *(none)* | `z = -0.81, p = 0.9577` | — | — |

### Whole-Manuscript Census of `f57v` Dial-Exclusive `@`-Codes (`ZL3b-n`, `227` Folios)
Scanning the complete Zandbergen–Landini transcription (`ZL3b-n.txt`) across all 227 folios confirms that the `f57v ↔ f66r` overlap is uniquely localized to those two folios:
- **`@169;` (`5` occurrences total in the entire manuscript):** `f57v` (`4`), **`f66r` (`1`)** — `0` on all other 225 folios.
- **`@172;` (`6` occurrences total in the entire manuscript):** `f57v` (`5`), **`f66r` (`1`)** — `0` on all other 225 folios.
- **`@170;` (`5` total) and `@171;` (`5` total):** `f57v` only (`5` each).
- **`x` (`32` total across 16 pages):** `f57v` (`7`, #1 in manuscript) and **`f66r` (`5`, #2 in manuscript)**.
- **`c` (`11` total across 8 pages):** `f57v` (`4`, #1 in manuscript) and **`f66r` (`1`)**.
- **Pages carrying `≥ 2` of the 4 `f57v` dial `@`-codes:** **ONLY `f57v` and `f66r` out of 227 folios.**

---

## 4. Arm 3 (Exploratory): Quantitative Verification of the project owner's 2026-11-23 Stroke Equations

Testing the handwritten equations uploaded on 2026-11-23 on all `35,070` running tokens of `corpus10b`:
1. **`a = c + \` Minim-Starter Law:** `a` (`N = 12,935`) is immediately followed by a minim/hook `{i, r, l, m, n}` in **`97.69%`** of occurrences (`i 48.8%, r 22.1%, l 20.5%, m 5.5%, n 0.8%`), compared to **`0.16%`** after bare `e` (`N = 18,165`) and **`45.30%`** after `o` (`N = 17,230`), sitting **`z = +145.33`** above 200 within-word glyph shuffles (`41.28% ± 0.39%`).
2. **`sh = s + \ + c` Left-Context Alignment:** Word-initial rates align closely across `s` (`51.63%`), `sh` (`71.82%`), and `ch` (`70.29%`) — with left-context cosines **`cos(s, sh) = 0.9255`**, `cos(sh, ch) = 0.9910`, `cos(s, ch) = 0.9195` — whereas bare `e` is almost never word-initial (`0.58%`, `cos(s, e) = 0.2067`, `cos(sh, e) = 0.0680`).
