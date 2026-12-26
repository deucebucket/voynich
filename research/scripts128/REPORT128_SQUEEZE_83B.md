> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 128 (Round 83b): Squeeze with Initial and Final Positional Signs and a Line-Coupled Source

- **Issue**: `source issue #373` (Review 3, Proposal 4; revises Round 83)
- **Preregistration**: [`scripts128/PREREG128_SQUEEZE_83B.md`](PREREG128_SQUEEZE_83B.md)
- **Shared Engine**: [`scripts128/common128.py`](common128.py)
- **Controls Pilot**: [`scripts128/1281_controls_pilot.py`](1281_controls_pilot.py) → [`results128/controls_pilot128.json`](../results128/controls_pilot128.json)
- **Voynich Held-Out Search**: [`scripts128/1282_run_voynich.py`](1282_run_voynich.py) → [`results128/squeeze83b_voynich.json`](../results128/squeeze83b_voynich.json)
- **Scope**: Purely structural, cryptographic-model, and information-theoretic measurement. **No decipherment claims and no assigned meanings.**

---

## Verdict: **`NOT_VIABLE` — REMOVES THE POSITIONAL-SIGN SQUEEZE LEG OF REVIEW RANK 2 (`0 / 9` ARM × VARIANT WINNERS PASS HELD-OUT EVAL; `0 / 2,520` CONFIGURATIONS PASS)**

Extending Round 83's squeeze to include **both** initial (`q`) and final (`p`) positional alphabets across `3` variants (`key_key`, `key_let`, `let_let`), `3` source arms (`IT` Italian prose, `LA` abbreviated Bede, and **`ACC`** line-coupled Durham accounts + Richmond inventories), and `2,520` FIT-optimized `(arm, variant, K, q, p)` configurations confirms Review 3's spot check on `F1`/`edge`/`cpl` — **and decisively falsifies the entire squeeze family on the joint `(h1, h2)` entropy plane**:

1. **What initial + final signs + line-coupled `ACC` DO fix:**
   - Adding an initial positional alphabet at `q ≈ 0.45–0.55` alongside `p ≈ 0.75` matches **`F1` (`0.856` vs Voynich `0.852`)**, **`edge` (`0.522–0.554` vs Voynich `0.531`)**, and **`n_sym99` (`20–24` vs Voynich `23`)** simultaneously.
   - Switching to the line-coupled medieval accounts arm (`ACC`, Durham accounts + Richmond inventories) supplies strong adjacent-line coupling (`cpl = 1.54–1.56` vs Voynich `1.20`).
2. **Why the entire positional-sign squeeze family STILL FAILS (`NOT_VIABLE`) on held-out EVAL:**
   - Real Voynich EVAL combines **high unigram entropy (`h1 = 3.985 bits`)** with **low conditional bigram entropy (`h2 = 2.588 bits`)**, yielding a first-order mutual information gap **`h1 - h2 = 1.397 bits`**.
   - **Across every single one of the `9` `(arm × variant)` FIT-selected winners — AND across the entire Pareto frontier of configurations that match `F1` and `edge` — `h2` is simultaneously far TOO HIGH (`2.953–3.282 bits`, `+2.4σ` to `+4.2σ` above Voynich `2.588`) while `h1` is TOO LOW (`3.486–3.810 bits`, `-1.2σ` to `-3.3σ` below Voynich `3.985`)!**
   - The squeezed texts' first-order mutual information `h1 - h2` never exceeds **`0.68 bits`** (`0.37–0.68 bits` across all 9 winners — **less than half of Voynich's `1.397 bits`**). Raising `K` to rescue `h1` pushes `h2` even higher; lowering `K` to rescue `h2` collapses `h1` well below `3.5 bits`.

---

## 1. Blind Controls Pilot (Executed & Audited Before Voynich EVAL — `7 / 7` PASS)

From [`scripts128/1281_controls_pilot.py`](1281_controls_pilot.py) → [`results128/controls_pilot128.json`](../results128/controls_pilot128.json):

- **TTR-matched interleaved splits (fixing Round 83's control defect):**
  - `IT`: `ttr_fit = 0.2014` vs `ttr_eval = 0.2074` (`|diff| = 0.0059`)
  - `LA`: `ttr_fit = 0.3294` vs `ttr_eval = 0.3370` (`|diff| = 0.0076`)
  - `ACC` (line-coupled Durham accounts + Richmond inventories): `ttr_fit = 0.1127` vs `ttr_eval = 0.1135` (**`|diff| = 0.0008`**), `wl = 4.49`, **`cpl_eval = 1.3684`**!

| Control | True / Restriction | Recovered `(K, q, p)` | EVAL `max \|z\|` (`CORE7`) | Key Diagnostic | Gate |
|---|---|---|---|---|---|
| **`PC-PLANT-ACC-key_key`** | `K=9, q=0.50, p=0.75` | `(10, 0.50, 0.75)` | **`0.24`** (`all_ok = True`) | `cpl = 1.587` (true `1.538`) | **PASS** |
| **`PC-PLANT-IT-key_key`** | `K=9, q=0.50, p=0.75` | `(10, 0.50, 0.75)` | **`0.09`** (`all_ok = True`) | All 7 core metrics within `0.1σ` | **PASS** |
| **`PC-PLANT-ACC-let_let`** | `K=9, q=0.50, p=0.75` | `(9, 0.50, 0.75)` | **`0.03`** (`all_ok = True`) | Exact `(9, 0.50, 0.75)` recovered | **PASS** |
| **`NC-FINAL-ONLY IT`** | `q = 0.0` | `edge = 0.437` vs `0.530` | misses `edge` & `h2 (3.21)` | Reproduces Round 83 | **PASS** |
| **`NC-FINAL-ONLY LA`** | `q = 0.0` | `edge = 0.434` vs `0.530` | misses `edge` & `h2 (3.27)` | Reproduces Round 83 | **PASS** |
| **`NC-FINAL-ONLY ACC`** | `q = 0.0` | `edge = 0.463` vs `0.530` | misses `edge` & `h2 (3.14)` | Reproduces Round 83 | **PASS** |
| **`NC-SHUF-VOY`** | within-page shuffled Voynich | — | `cpl = 1.008` (vs `1.179`) | Coupling destroyed | **PASS** |

---

## 2. Real Voynich Held-Out EVAL Results (`2,520` FIT Configs Searched)

**Voynich EVAL target (tolerances):** `h2 = 2.588 (±0.15)`, `h1 = 3.985 (±0.15)`, `wl = 4.244 (±0.25)`, `ttr = 0.251 (±0.04)`, `F1 = 0.852 (±0.03)`, `edge = 0.531 (±0.04)`, `n_sym99 = 23 (±4)`, `cpl = 1.201`, **`h1 - h2 = 1.397 bits`**.

### Best FIT-Selected Configuration per `(Arm × Variant)` Read Strictly on Held-Out EVAL

| Arm | Variant | `(K, q, p)` | **`h2`** (`z`) | **`h1`** (`z`) | **`h1 - h2`** | `F1` (`z`) | `edge` (`z`) | `n_sym99` (`z`) | `ttr` | `cpl` | `ok_core6` |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Voynich EVAL** | — | — | **`2.588`** | **`3.985`** | **`1.397`** | **`0.852`** | **`0.531`** | **`23`** | `0.251` | `1.201` | *(target)* |
| `ACC` | `key_key` | `(8, 0.55, 0.75)` | `3.084` (`+3.3`) | `3.714` (`-1.8`) | `0.630` | `0.856` (`+0.1`) | `0.547` (`+0.4`) | `20` (`-0.8`) | `0.182` | `1.560` | **False** |
| `ACC` | `key_let` | `(6, 0.55, 0.75)` | `3.060` (`+3.1`) | `3.686` (`-2.0`) | `0.626` | `0.856` (`+0.1`) | `0.545` (`+0.3`) | `22` (`-0.2`) | `0.181` | `1.550` | **False** |
| `ACC` | `let_let` | `(6, 0.55, 0.75)` | `3.008` (`+2.8`) | `3.676` (`-2.1`) | `0.668` | `0.856` (`+0.1`) | `0.535` (`+0.1`) | `36` (`+3.2`) | `0.180` | `1.540` | **False** |
| `IT` | `key_key` | `(10, 0.55, 0.70)` | `2.953` (`+2.4`) | `3.637` (`-2.3`) | `0.684` | `0.823` (`-1.0`) | `0.550` (`+0.5`) | `22` (`-0.2`) | `0.258` | `1.083` | **False** |
| `IT` | `key_let` | `(9, 0.30, 0.75)` | `3.131` (`+3.6`) | `3.810` (`-1.2`) | `0.679` | `0.856` (`+0.1`) | `0.496` (`-0.9`) | `24` (`+0.2`) | `0.277` | `1.060` | **False** |
| `IT` | `let_let` | `(8, 0.55, 0.75)` | `2.977` (`+2.6`) | `3.672` (`-2.1`) | `0.695` | `0.856` (`+0.1`) | `0.570` (`+1.0`) | `33` (`+2.5`) | `0.261` | `1.027` | **False** |
| `LA` | `key_key` | `(9, 0.45, 0.75)` | `3.217` (`+4.2`) | `3.618` (`-2.4`) | `0.401` | `0.857` (`+0.2`) | `0.522` (`-0.2`) | `23` (`+0.0`) | `0.325` | `1.112` | **False** |
| `LA` | `key_let` | `(6, 0.55, 0.75)` | `3.115` (`+3.5`) | `3.486` (`-3.3`) | `0.371` | `0.872` (`+0.6`) | `0.554` (`+0.6`) | `35` (`+3.0`) | `0.325` | `1.093` | **False** |
| `LA` | `let_let` | `(6, 0.00, 0.85)` | `3.178` (`+3.9`) | `3.544` (`-2.9`) | `0.366` | `0.918` (`+2.2`) | `0.434` (`-2.4`) | `31` (`+2.0`) | `0.290` | `1.094` | **False** |

### Pareto Frontier Check (Best `(h1, h2)` Among ALL FIT Configs Matching `F1` & `edge`)

Across every arm and variant where `F1` and `edge` match simultaneously on FIT, **no configuration reaches `h2 < 2.98` or `h1 > 3.81` on EVAL** (`ACC key_key: h2 = 3.084, h1 = 3.714`; `IT key_key K=18: h2 = 2.996, h1 = 3.614`; `LA key_key K=6: h2 = 3.137, h1 = 3.517`). Every single candidate fails `ok_core6` by `>= 2.4σ` on `h2` and `>= 1.2σ–3.3σ` on `h1` simultaneously.

---

## 3. Structural Implication & Limits

- **Closes `#373` cleanly:** Removes the positional-sign squeeze leg of Review Rank 2. Even when initial and final positional alphabets are both allowed (`q > 0, p > 0`) and paired with a genuinely line-coupled medieval accounts source (`ACC`), a key-squeeze cipher cannot simultaneously produce Voynich's `h1 = 3.99 bits` and `h2 = 2.59 bits` (`h1 - h2 = 1.40 bits` sequential predictability) while matching `F1 = 0.852` and `edge = 0.531`.
- **Limits:** Tested homophonic/key-squeeze encodings where each source character maps to 1 medial key + optional 1 initial/final positional sign (1-to-1 length preserving). Variable-length multi-glyph expansions (e.g., verbose ciphers splitting single source letters into rigid multi-glyph templates like `qo+k+edy`) are a separate family (C5/C7) not covered by length-preserving squeezes.
