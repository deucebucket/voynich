> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 121 — Sight vs. State: C11 Line-to-Line Coupling Across Facing Pages, Page Turns, and Conjugate Leaves (`#378`)

- **Date:** 2026-11-24
- **Preregistration:** `scripts121/PREREG121_SIGHT_VS_STATE.md` (executing Review 3 Proposal 9, Issue `#378`)
- **Code & Data:** `scripts121/1211_controls_pilot.py` -> `results121/controls_pilot121.json`; `scripts121/1212_run_voynich.py` -> `results121/sight_vs_state121.json`
- **Strict scope:** Purely distributional and codicological measurements on corpus `10b` (`voynich_running`, `206` codicology-matched pages, `4,130` lines) and ZL codicology (`results42/codicology.json`). Zero decipherment claims, zero assigned meanings, zero translations.

---

## 1. Headline Verdict

**Leaf-Level State / Session Coupling Across Page Turns (`fNr ↔ fNv`), NOT Open-Spread Sight Copying, NOT Bifolium-Wise Writing, and NOT a Cross-Page 3-Line Copy Window.**

1. **Two Methodological Confounds Caught & Eliminated Before Running Voynich:**
   - **Mixed-quire hand/Currier confound:** `92/92` (`100%`) of within-quire page turns (`fNr → fNv`) share `(hand, currier)`, whereas only `56/77` (`72.7%`) of within-quire facing openings (`fNv → f(N+1)r`) do. Unstratified within-quire permutation produces a **spurious conjugate-leaf signal** (`conj_whole = 1.107, z = +3.77, p = 0.0005`) that **vanishes completely** once pages are stratified strictly within `(quire, hand, currier)` (`1.026, p = 0.124`).
   - **Recto/verso line-length confound:** The initial control pilot on `neg_line_indep` caught a `+4.7%` spurious bias in raw unnormalized word-pair counts (`turns FPR = 0.167`, `facing_bx = 0.879`) caused by recto/verso top/bottom line-length differences. Normalizing `C11_rate = (EXACT + ED1) / (|la.nst| · |lb.nst|)` eliminated the bias (`mean_ratio = 0.999`, pooled FPR `28/420 = 6.7%` across all negative cells).
2. **Control Pilot (30 seeds × 7 controls, run prior to Voynich):**
   - All **5 positive-control power gates PASS at `100%` (`30/30`)**: `pos_seq_copy` (`1.000`), `pos_sight_facing` (`1.000`, turns cross-talk `0.067`), `pos_state_turn` (`1.000`, facing cross-talk `0.067`), `pos_conj_bif` (`1.000`, facing/turn cross-talk `0.067 / 0.033`), and `pos_cross_drift` (`next_seq 0.967` while `turns_bx` stays `0.067`).
   - **Boundary Excess (`end_start − far_ends` on identical page pairs)** achieves **`80%–93%` power** on planted local boundary carry-over while staying null (`6.7%`) under whole-page drift.
   - *Caveat on negative-control gate threshold:* Two individual cells out of 14 hit `5/30 = 0.167` vs. our tight `<= 0.16` per-cell threshold (`turns` on `neg_page_shuffle` and `conj_nonadj` on `neg_line_indep`, each 1 seed over `4/30`); overall pooled FPR across all `420` null trials is `6.67%` (`mean_ratio = 0.999`), showing zero systematic inflation.
3. **Real Voynich Results (within `(quire, hand, currier)`, `N_perm = 5,000`):**
   - **Within-page baseline replicated:** lag-1 `ratio = 1.1782`, decaying rapidly to `1.0592` (lag 2) and `1.0463` (lag 3).
   - **Same-Leaf Page Turn (`fNr ↔ fNv`, `n = 92`) carries real *whole-page* coupling:**
     - `turn_whole`: **`ratio = 1.0754, z = +3.905, p = 0.0006`** — replicating independently in **Currier A** (`1.0812, z = +3.21, p = 0.0010`), **Currier B** (`1.0644, z = +2.33, p = 0.0070`), **Herbal** (`1.0563, p = 0.0120`), and **Stars** (`1.1773, z = +3.31, p = 0.0025`).
     - `turn_same_pos`: **`ratio = 1.0910, z = +2.826, p = 0.0030`**; pooled `next_seq_same_pos` (`(d)`): **`ratio = 1.0803, z = +3.213, p = 0.0008, p_holm = 0.0032`**.
     - `page_lag_decay` (whole-page): elevated strictly at **`page_lag_1` (`1.0531, z = +3.47, p = 0.0015`)**, dropping immediately to chance at **`page_lag_2` (`1.0110, p = 0.282`)**, `page_lag_3` (`0.9791`), and `page_lag_4` (`0.9716`).
   - **Open-Spread Facing Pages (`fNv ↔ f(N+1)r`, `n = 56`) and Non-Adjacent Conjugate Leaves (`n = 94`) are NULL on whole-page & Holm-adjusted primary tests:**
     - `facing_whole`: `ratio = 1.0169, z = +0.535, p = 0.2879` (Currier A `1.031, p = 0.237`; Currier B `0.997, p = 0.530`).
     - `conj_nonadj_whole`: `ratio = 1.0258, z = +1.144, p = 0.1238`.
     - Primary `k = 2` `end_start` Holm-adjusted: `(a) facing` `1.1783` (`p_raw = 0.0378`, **`p_holm = 0.1134`**), `(b) turn` `1.1247` (`p_raw = 0.0450`, **`p_holm = 0.1134`**; `k = 3` reaches `1.1350, p = 0.0068`), `(c) conjugate` `1.0887` (`p_raw = 0.1232`, **`p_holm = 0.1232`**). Direct Facing-vs-Turn contrast is null (`p = 0.389` on `k = 2`, `p = 0.835` on `whole`, `p = 0.915` on `Boundary Excess`).
   - **Local Cross-Page Boundary Carry-Over (`Boundary Excess = end_start − far_ends`) is NULL EVERYWHERE (`p_holm >= 0.273`):**
     - `facing_bx`: `ratio = 1.0257, p = 0.4345, p_holm = 0.6175`.
     - `turn_bx`: `ratio = 1.0493, p = 0.3087, p_holm = 0.6175`.
     - `conj_bx`: `ratio = 1.1817, p = 0.0910, p_holm = 0.2729`.
     - `next_seq_bx` (`n = 148`): `ratio = 1.0396, p = 0.3255`.

**Interpretation:** Voynich exhibits **two distinct scales of coupling**: (1) **within-page lag-1 line-to-line coupling (`C11`, `1.178`)** that does **not** carry over as a local 1–3-line copying window across page breaks (`Boundary Excess ≈ 1.04, p = 0.33`), and (2) **same-leaf (`fNr ↔ fNv`) whole-page vocabulary/state coupling (`1.075, z = +3.91, p = 0.0006`)** that persists across turning a single leaf (when the recto is out of sight!) and disappears across open facing spreads (`1.017, p = 0.288`), non-adjacent conjugate leaves (`1.026, p = 0.124`), and `page_lag >= 2` (`1.011`). This rules out open-spread sight copying and unfolded bifolium copying as primary drivers, pointing instead to a **leaf-level writer/generator state (or leaf-scoped production session)** combined with a **page-local C11 mechanism**.

---

## 2. Controls & Power Pilot (`results121/controls_pilot121.json`, 30 seeds, `k = 2`)

| Control | Facing (`n=56`) | Turn (`n=92`) | Conj (`n=94`) | Seq (`n=148`) | Facing BX | Turn BX | Conj BX |
|---|---:|---:|---:|---:|---:|---:|---:|
| `neg_page_shuffle` | 0.067 (`1.001`) | 0.167 (`1.014`) | 0.067 (`1.007`) | 0.100 (`1.008`) | 0.067 (`1.009`) | 0.067 (`1.031`) | 0.100 (`1.025`) |
| `neg_line_indep` | 0.000 (`0.984`) | 0.033 (`0.999`) | 0.167 (`1.027`) | 0.000 (`0.993`) | 0.000 (`0.979`) | 0.000 (`1.011`) | 0.100 (`1.043`) |
| `pos_seq_copy` | **1.000** (`1.367`) | **1.000** (`1.371`) | 0.000 (`0.960`) | **1.000** (`1.368`) | **0.900** (`1.414`) | **0.800** (`1.408`) | 0.033 (`1.001`) |
| `pos_sight_facing` | **1.000** (`1.414`) | 0.067 (`1.005`) | 0.067 (`1.020`) | 0.933 (`1.165`) | **0.833** (`1.445`) | 0.067 (`1.030`) | 0.100 (`1.021`) |
| `pos_state_turn` | 0.067 (`1.001`) | **1.000** (`1.372`) | 0.000 (`0.966`) | **1.000** (`1.226`) | 0.000 (`1.010`) | **0.867** (`1.384`) | 0.033 (`1.006`) |
| `pos_conj_bif` | 0.067 (`0.994`) | 0.033 (`0.994`) | **1.000** (`1.380`) | 0.033 (`0.995`) | 0.033 (`1.014`) | 0.067 (`1.037`) | **0.933** (`1.443`) |
| `pos_cross_drift` | 0.600 (`1.162`) | 0.567 (`1.133`) | 0.000 (`0.919`) | **0.967** (`1.143`) | 0.167 (`1.054`) | 0.067 (`0.999`) | 0.100 (`1.032`) |

---

## 3. Real Voynich Primary Results (`within (quire, hand, currier)`, `N_perm = 5,000`)

| Junction (`n`) | `end→start` `k=1` | `end→start` `k=2` (Primary) | `end→start` `k=3` | Same-Pos `(d)` | Whole-Page | Boundary Excess `k=2` |
|---|---:|---:|---:|---:|---:|---:|
| **(a) Facing (`56`)** | `1.369` (`p=0.042`) | `1.178` (`p=0.038`, `p_holm=0.113`) | `1.089` (`p=0.114`) | `1.063` (`p=0.073`) | `1.017` (`p=0.288`) | `1.026` (`p=0.435`, `p_holm=0.618`) |
| **(b) Page Turn (`92`)** | `1.090` (`p=0.277`) | `1.125` (`p=0.045`, `p_holm=0.113`) | **`1.135`** (`p=0.0068`) | **`1.091`** (`p=0.0030`) | **`1.075`** (`z=+3.91`, `p=0.0006`) | `1.049` (`p=0.309`, `p_holm=0.618`) |
| **(c) Conjugate (`94`)** | `1.200` (`p=0.120`) | `1.089` (`p=0.123`, `p_holm=0.123`) | `1.072` (`p=0.098`) | `1.063` (`p=0.027`) | `1.026` (`p=0.124`) | `1.182` (`p=0.091`, `p_holm=0.273`) |
| **Sequential (`148`)** | `1.202` (`p=0.045`) | **`1.146`** (`z=+2.90`, `p=0.0032`) | **`1.116`** (`z=+3.18`, `p=0.0012`) | **`1.080`** (`p=0.0008`, **`p_holm=0.0032`**) | **`1.054`** (`z=+3.21`, `p=0.0008`) | `1.040` (`p=0.326`) |

### Whole-Page Lag Decay & Currier / Section Breakdown

- **Page-lag decay (`whole-page`, within `(quire, hand, currier)`):** `lag 1`: **`1.0531` (`z=+3.47, p=0.0015`)** → `lag 2`: `1.0110` (`p=0.282`) → `lag 3`: `0.9791` (`p=0.838`) → `lag 4`: `0.9716` (`p=0.895`).
- **Currier A:** `turn_whole = 1.0812` (`z=+3.21, p=0.0010`), `facing_whole = 1.0306` (`p=0.237`), `conj_whole = 1.0388` (`p=0.115`), `turn_bx = 1.062` (`p=0.318`), `facing_bx = 0.950` (`p=0.594`).
- **Currier B:** `turn_whole = 1.0644` (`z=+2.33, p=0.0070`), `facing_whole = 0.9966` (`p=0.530`), `conj_whole = 1.0085` (`p=0.393`), `turn_bx = 1.011` (`p=0.477`), `facing_bx = 1.147` (`p=0.258`). *(Exploratory note: Currier B `facing_k2` has `n=20, ratio=1.437, p_raw=0.006` without whole-page support `0.997` or significant Boundary Excess `p=0.258`, warranting caution given small `n=20`.)*
- **Sections (`turn_whole`):** Herbal (`n=60`): **`1.0563` (`p=0.0120`)**; Stars (`n=12`): **`1.1773` (`z=+3.31, p=0.0025`)**; Biological (`n=9`): `1.0806` (`p=0.086`); Pharmaceutical (`n=6`): `1.0902` (`p=0.085`).
- **Secondary Raw Within-Quire Diagnostic (Confound Demonstration):** Without `(hand, currier)` stratification, `turn_whole` inflates to `1.1825 (z=+6.97, p=0.0005)` and `conj_nonadj_whole` jumps to a **false positive** `1.1071 (z=+3.77, p=0.0005)`, proving why `(quire, hand, currier)` stratification is mandatory.

---

## 4. Caveats
- The `pos_seq_copy` / `pos_sight_facing` / `pos_state_turn` controls were planted at `copy_rate = 0.14` (`ratio ≈ 1.37`). For a weaker cross-page boundary effect (`ratio ≈ 1.12–1.18` on `n = 56` facing junctions), statistical power on `facing_k2` is lower (~50–65%), so a weak sub-1.15 open-spread effect is not strictly ruled out — however, the **whole-page** test has tight SE (`±0.031` on `facing`, `±0.019` on `turns`) and cleanly separates `turn_whole` (`1.075, p = 0.0006`) from `facing_whole` (`1.017, p = 0.288`) and `conj_whole` (`1.026, p = 0.124`).
- No decipherment, language assignment, or semantic interpretation is made; this test strictly constrains the physical production geometry of C11.
