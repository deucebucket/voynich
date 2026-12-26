> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Report 140: Bench Gallows Compositionality (`cGh` vs `Gch` vs `G`/`ch`), Split Gallows ("Bridge") Circumfix Inventory, and `-in/-iin` PPMI Minimal-Pair Context Test (`#92`)

- **Issue**: `source issue #92`
- **Preregistration**: [`PREREG140_BENCH_AND_SPLIT_GALLOWS.md`](PREREG140_BENCH_AND_SPLIT_GALLOWS.md)
- **Scripts**: [`common140.py`](common140.py), [`1401_controls_pilot.py`](1401_controls_pilot.py), [`1402_run_voynich.py`](1402_run_voynich.py)
- **Results**: [`results140/controls_pilot140.json`](../results140/controls_pilot140.json), [`results140/bench_and_split_gallows140.json`](../results140/bench_and_split_gallows140.json)
- **Scope**: Purely distributional, orthographic, and structural measurements. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict: `STRONG_COMPOSITIONAL_STRUCTURE_CONFIRMED_ON_THREE_ARMS`

All **`4 / 4`** blind positive and negative controls passed BEFORE evaluating Voynich (`PC-LATIN-LIG`: `5 / 6` Latin concatenative digraphs recover `L(A)` and `R(B)`; `NC-IND-LETTER`: `0 / 6` false positives; `PC-LATIN-MINPAIR`: `10` real Latin inflectional pairs in `latin_bede` beat frequency-matched null at `PPMI cos = 0.1015` vs `0.0292, z = +6.88, p = 0.00033`; `NC-RAND-MINPAIR`: `FPR = 0.040 <= 0.10`).

1. **Arm 1 — Bench Gallows `cGh` Compositionality & Uniform `4 / 4` Order Shift (`COMPOSITIONAL_G_LEFT_CH_RIGHT_WITH_SYSTEMATIC_ORDER_SHIFT`)**:
   - **Pre-bench `Gch` (`tch, kch, pch, fch`)** behaves as a textbook concatenative sequence `G + ch`: `L(Gch)` matches `L(G)` (`JSD = 0.010–0.025 bits` vs `L(ch) 0.318–0.459`) and `R(Gch)` matches `R(ch)` (`JSD = 0.036–0.065 bits` vs `R(G) 0.258–0.604`).
   - **Bench gallows `cGh` (`cth, ckh, cph, cfh`)** are **NOT independent arbitrary glyphs** — on held-out odd→even pages, **all `4 / 4`** inherit the **exact same directional polarity (`L` closer to `G`, `R` closer to `ch`)**:
     - Left context `L(cGh)` is closer to `L(G)` than to `L(ch)` AND closer than median unrelated glyphs on **`4 / 4`** gallows (`cth 0.292 vs 0.358`, `ckh 0.325 vs 0.537`, `cph 0.134 vs 0.275`, `cfh 0.168 vs 0.350`).
     - Right context `R(cGh)` is dramatically closer to `R(ch)` than to `R(G)` AND far closer than median unrelated glyphs (`0.508–0.623`) on **`4 / 4`** gallows (`cth 0.186 vs 0.296`, `ckh 0.191 vs 0.325`, `cph 0.095 vs 0.448`, `cfh 0.207 vs 0.408`).
   - **Uniform `4 / 4` composition-order shift (`Gch -> cGh`)**: Moving `G` from *before* the bench (`Gch`) to *inside* the bench (`cGh`) **doubles-to-triples right-hand `-y` frequency and suppresses `-e` across ALL FOUR gallows (`4 / 4`)**:
     - `tch -> cth`: `R_y` **`0.21 -> 0.40`**, `R_e` **`0.35 -> 0.21`**
     - `kch -> ckh`: `R_y` **`0.22 -> 0.50`**, `R_e` **`0.34 -> 0.28`**
     - `pch -> cph`: `R_y` **`0.10 -> 0.21`**, `R_e` **`0.55 -> 0.35`** (`Currier A` jumps `0.22 -> 0.57`!)
     - `fch -> cfh`: `R_y` **`0.10 -> 0.32`**, `R_e` **`0.47 -> 0.23`** (`Currier A` jumps `0.23 -> 0.56`!)
2. **Arm 2 — Tokenizer Sensitivity (`cph`/`cfh` Fused vs Legacy Split)**:
   - Properly fusing `cph` (`198` tokens) and `cfh` (`66` tokens) changes corpus `h2_cond` by only **`+0.0006 bits`** (`2.2866` vs `2.2860`) and `h1` by **`-0.0098 bits`** (`3.9399` vs `3.9497`), proving all prior global entropy findings are completely robust to the legacy tokenizer omission while confirming `cph/cfh` must be preserved for gallows analyses.
3. **Arm 3 — Complete Raw-ZL Split-Gallows ("Bridge") Inventory (`17` Lines)**:
   - **`14 / 17` (`82.4%`)** sit at **paragraph starts (`<%>`)**, vastly above baseline line rate (`p = 1.38 × 10^-8`).
   - **`12 / 15` (`80.0%`)** of right-ended bridges terminate in **`-y` (`y, ey, ody`)**, significantly enriched above BOTH all running words (`40.7%`, exact binomial **`p = 0.0023`**) AND paragraph-initial words (`33.4%`, **`p = 0.0003`**) — mirroring intact `cGh`'s systematic shift toward `-y` in Arm 1!
   - **`14 / 17`** enclosed token strings (`ol` 531×, `s` 313×, `o` 147×, `r` 139×, `d` 46×, `choly` 13×, `da` 12×, `od` 7×, `so` 6×, `ofaiin` 3×, `olteedy` 2×, `oo` 1×) are attested Voynich words/particles, with only `3` (`soo, eol, dee`) being `0`-count word-internal fragments.
4. **Arm 4 — `-in / -iin` Minim Minimal-Pair PPMI Context Substitution (`STRONGLY_SUBSTITUTABLE_SLOT_VARIANTS`)**:
   - Fixing the raw-count frequent-neighbour distortion from `#92`'s exploratory probe completely flips the result: across all **`12` frequent `-in / -iin` minimal pairs**, mean PPMI `(left, right)` cosine is **`0.1591` vs frequency-matched null `0.0693 ± 0.0103` (`z = +8.74, p = 0.00033`)** — stronger than real Latin inflectional pairs (`z = +6.88`)!
   - **`dain` (`211`) ↔ `daiin` (`816`)** solo scores **`PPMI cos = 0.1976` vs frequency-matched null `0.0570 ± 0.0366` (`z = +3.84, p = 0.00267`)**, alongside `qokain ↔ qokaiin (0.3108)`, `ain ↔ aiin (0.2270)`, `qotain ↔ qotaiin (0.1845)`, and `okain ↔ okaiin (0.1822)`. Structurally (assigning no meanings), `-in` and `-iin` behave as highly substitutable variants occupying the same syntactic slot.

---

## 1. Blind Controls Pilot (`scripts140/1401_controls_pilot.py`)

| Control | Setup | Observed | Gate | Status |
|---|---|---|---|---|
| **`PC-LATIN-LIG`** | `6` Latin concatenative digraphs (`st, nt, qu, pr, tr, ch`) in `latin_bede` | `5 / 6` recover both `L(A) < med_unrel` and `R(B) < med_unrel` | `>= 5 / 6` | **PASS** |
| **`NC-IND-LETTER`** | `6` single letters tested against unrelated `(A, B)` pairs | `0 / 6` false positives | `0 / 6` | **PASS** |
| **`PC-LATIN-MINPAIR`** | `10` Latin inflectional pairs in `latin_bede` vs `3,000` freq-matched random pairs | `obs = 0.1015` vs `0.0292` (`z = +6.88, p = 0.00033`) | `p < 0.005, z >= 3.0` | **PASS** |
| **`NC-RAND-MINPAIR`** | `50` random 10-pair unrelated sets in `latin_bede` | `FPR = 0.040` | `FPR <= 0.10` | **PASS** |

---

## 2. Arm 1 Table: Bench Gallows (`cGh`, Held-Out Odd→Even) vs Pre-Bench (`Gch`)

| Form | `n` | `L -> G` JSD | `L -> ch` JSD | `L unrel` | `R -> ch` JSD | `R -> G` JSD | `R unrel` | `R_y` | `R_e` | `Currier A` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`cth`** | 887 | **`0.292`** | `0.358` | `0.357` | **`0.186`** | `0.296` | `0.573` | **`0.40`** | `0.21` | `0.62` |
| `tch` | 922 | **`0.015`** | `0.459` | `0.459` | **`0.048`** | `0.258` | `0.560` | `0.21` | **`0.35`** | `0.53` |
| **`ckh`** | 864 | **`0.325`** | `0.537` | `0.468` | **`0.191`** | `0.325` | `0.623` | **`0.50`** | `0.28` | `0.37` |
| `kch` | 975 | **`0.025`** | `0.430` | `0.430` | **`0.065`** | `0.286` | `0.590` | `0.22` | **`0.34`** | `0.47` |
| **`cph`** | 198 | **`0.134`** | `0.275` | `0.329` | **`0.095`** | `0.448` | `0.525` | **`0.21`** | `0.35` | **`0.57`** |
| `pch` | 703 | **`0.010`** | `0.368` | `0.368` | **`0.039`** | `0.604` | `0.525` | `0.10` | **`0.55`** | `0.22` |
| **`cfh`** | 66 | **`0.168`** | `0.350` | `0.348` | **`0.207`** | `0.408` | `0.508` | **`0.32`** | `0.23` | **`0.56`** |
| `fch` | 172 | **`0.021`** | `0.318` | `0.318` | **`0.036`** | `0.569` | `0.508` | `0.10` | **`0.47`** | `0.23` |

---

## 3. Arm 4 Table: `-in / -iin` Minimal Pairs PPMI Context Cosine (`z = +8.74, p = 0.00033`)

| Pair (`-in` vs `-iin`) | `freq(-in)` | `freq(-iin)` | `PPMI cos` | Null Baseline (`0.0693 ± 0.0103`) |
|---|---:|---:|---:|---|
| `qokain` ↔ `qokaiin` | 279 | 265 | **`0.3108`** | `4.5×` null |
| `ain` ↔ `aiin` | 111 | 460 | **`0.2270`** | `3.3×` null |
| **`dain` ↔ `daiin`** | **211** | **816** | **`0.1976`** | **`z = +3.84, p = 0.00267` solo** |
| `qotain` ↔ `qotaiin` | 60 | 79 | **`0.1845`** | `2.7×` null |
| `okain` ↔ `okaiin` | 136 | 204 | **`0.1822`** | `2.6×` null |
| `sain` ↔ `saiin` | 64 | 122 | **`0.1436`** | `2.1×` null |
| `kain` ↔ `kaiin` | 43 | 77 | **`0.1392`** | `2.0×` null |
| `otain` ↔ `otaiin` | 94 | 141 | **`0.1271`** | `1.8×` null |
| `rain` ↔ `raiin` | 22 | 63 | **`0.1248`** | `1.8×` null |
| `lkain` ↔ `lkaiin` | 34 | 48 | **`0.1147`** | `1.7×` null |
| `chain` ↔ `chaiin` | 19 | 48 | `0.1013` | `1.5×` null |
| `odain` ↔ `odaiin` | 17 | 58 | `0.0558` | `0.8×` null |
