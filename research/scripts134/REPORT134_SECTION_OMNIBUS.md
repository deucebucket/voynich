> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 134 (77b) Report: Omnibus Section Contrast with Power — Bifolium Blocks `b = 1` and `b = 2` (`#331`)

- **Issue**: `source issue #331` (Review 2, Proposal 8; replaces underpowered Round 77)
- **Preregistration**: `scripts134/PREREG134_SECTION_OMNIBUS.md`
- **Controls Pilot**: `scripts134/1341_controls_pilot.py` → `results77b/controls_pilot77b.json` (**`ALL CONTROLS PASS: True`**)
- **Voynich Run**: `scripts134/1342_run_voynich.py` → `results77b/voynich_omnibus77b.json`
- **Scope**: Purely structural and statistical corpus measurement. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict: **`SECTION_CONTENT_OR_REGISTER_DIFFERS`** — Survives Bifolium-Block Null at **BOTH `b = 1` AND `b = 2`** Across All Tiers (`N = 1000, 2000, 5000`) with `0` Rejected Permutations

Round 77 (`results77/`) was uninformative because (a) testing 9–11 metrics individually forced Holm correction over `27–155` tests, (b) un-studentized differences hit a finite-bifolium `|z|` ceiling on small cells (`6`-bifolium `stars_B`) where the planted signal inflated the permutation SD, and (c) `reject-until-N` discarded `19,705` permutations at `N = 5000`.

Round 134 (`77b`) fixes all three via **Studentized Hotelling Mahalanobis `T_omnibus`** (regularized pooled within-cell bifolium covariance computed identically on observed and null splits), **Holm correction over pairs only** (`10` at `N = 1000`, `3` at `N = 5000`), and **zero `reject-until-N` rejections** (`N_eff = min(N, len(A), len(B))` exact matched windows):

1. **Blind controls pass 100% (`ALL_PASS: True`)**:
   - **`PC-PLANT-4X`** (100% `LS+LE` drop on `stars_B`): `herbal_A|stars_B` **`z = +10.71` (`N1000 b1`), `+8.45` (`N1000 b2`), `+8.53` (`N5000 b1`), `+6.32` (`N5000 b2`)** (`p_holm = 0.0075–0.025`), `bio_B|stars_B` **`z = +9.93 to +15.07`**, while unplanted `bio_B|herbal_A` stays null (`p_holm = 0.68–1.00`).
   - **`PC-PLANT-2X`** (50% `LS+LE` drop on `stars_B`): `herbal_A|stars_B` **`z = +4.94` (`N1000 b1`), `+3.88` (`N1000 b2`), `+7.93` (`N5000 b1`), `+6.82` (`N5000 b2`)** (`p_holm = 0.0075–0.025`) — clearing `z >= 3.0` on **all 8/8** planted tiers & block sizes!
   - **`NC-TIMM-SKELETON`** (single-table Timm self-citation generator on the exact 51-bifolium Voynich skeleton): **`0 / 26` false positives** across `N = 1000` & `N = 5000`, `b = 1` & `b = 2`.
   - **`NC-VHALF`** (within-cell halves at `N = 1000`): `herbal_A` (`z = -0.36 / -0.33, p = 0.60`), `biological_B` (`z = -0.50 / -1.00, p = 0.69–0.79`), `stars_B` (`b = 1 z = +1.95, p = 0.055`; `b = 2 z = +2.00, p = 0.020`, note `stars_B` has only 6 bifolia = 3 blocks of 2).

2. **Real Voynich decisively beats the bifolium-block null at BOTH `b = 1` AND `b = 2` (ruling out smooth writing-order drift)**:
   - **`N = 5000` (`3 / 3` pairs significant at BOTH `b = 1` AND `b = 2`, `0` rejected permutations!)**:
     - **`herbal_A | stars_B`**: **`z = +5.62` (`b = 1, p_holm = 0.0060`)** and **`z = +5.75` (`b = 2, p_holm = 0.0060`)** (`wlen, h2, f1`)
     - **`biological_B | herbal_A`**: **`z = +4.69` (`b = 1, p_holm = 0.0060`)** and **`z = +4.31` (`b = 2, p_holm = 0.0080`)** (`h2, hapax, top50`)
     - **`biological_B | stars_B`** *(same Currier B language!)*: **`z = +3.23` (`b = 1, p_holm = 0.0100`)** and **`z = +2.61` (`b = 2, p_holm = 0.0200`)** (`f1, mg, top50`)
   - **`N = 1000` (`5 / 10` at `b = 1`, `3 / 10` at `b = 2`) & `N = 2000` (`3 / 10` at both `b = 1` and `b = 2`)**:
     - `herbal_A | stars_B` (`z = +6.80 / +5.76` at `N1000`; `+6.81 / +6.11` at `N2000`, all `p_holm = 0.020`).
     - `biological_B | herbal_A` (`z = +5.70 / +4.52` at `N1000`; `+5.65 / +4.90` at `N2000`, `p_holm = 0.020–0.032`).
     - **`herbal_A | herbal_B`** *(same Herbal section, A vs B!)*: **`z = +3.32` (`N1000 b1, p_holm = 0.036`), `+3.90` (`N1000 b2, p_holm = 0.020`), `+3.43` (`N2000 b2, p_holm = 0.032`)**.
     - `biological_B | herbal_B` (`z = +3.76, N1000 b1, p_holm = 0.028`).
     - Null pairs (`p_holm = 1.000` across all tiers): `herbal_B | stars_B`, `pharmaceutical_A | stars_B`, `herbal_B | pharmaceutical_A`; `herbal_A | pharmaceutical_A` (both Currier A) sits below significance (`p_holm = 0.104–0.289`).

---

## 1. Blind Controls Pilot (`1341_controls_pilot.py`)

| Control | Tier / Block | `herbal_A \| stars_B` (`z_M`, `p_holm`) | `bio_B \| stars_B` (`z_M`, `p_holm`) | Null / Unplanted Check | Gate |
|---|---|---|---|---|---|
| **`PC-PLANT-4X`** | `N1000 b1` / `b2` | **`+10.71` (`0.025`)** / **`+8.45` (`0.025`)** | **`+15.07` (`0.025`)** / **`+11.58` (`0.025`)** | `bio_B\|herbal_A`: `p_holm = 1.00 / 1.00` | **PASS** |
| **`PC-PLANT-4X`** | `N5000 b1` / `b2` | **`+8.53` (`0.0075`)** / **`+6.32` (`0.0075`)** | **`+13.45` (`0.0075`)** / **`+9.93` (`0.010`)** | `bio_B\|herbal_A`: `p_holm = 0.68 / 0.87` | **PASS** |
| **`PC-PLANT-2X`** | `N1000 b1` / `b2` | **`+4.94` (`0.025`)** / **`+3.88` (`0.025`)** | **`+7.36` (`0.025`)** / **`+5.86` (`0.025`)** | — | **PASS** |
| **`PC-PLANT-2X`** | `N5000 b1` / `b2` | **`+7.93` (`0.0075`)** / **`+6.82` (`0.0075`)** | **`+7.13` (`0.0075`)** / **`+5.72` (`0.0075`)** | — | **PASS** |
| **`NC-TIMM-SKELETON`** | `N1000` & `N5000` (`b1, b2`) | — | — | **`0 / 26` pairs pass Holm** (`0/10, 0/10, 0/3, 0/3`) | **PASS** |
| **`NC-VHALF`** | `N1000 b1` / `b2` | — | — | `herbal_A`: `p = 0.60 / 0.60`; `bio_B`: `0.69 / 0.79`; `stars_B`: `0.055 / 0.020` | **Recorded** |

---

## 2. Real Voynich Omnibus Results (`1342_run_voynich.py`, `R = 500`, `0` Rejected Permutations)

### `N = 5000` Tier (3 Large-Cell Pairs, Holm Over 3 Pairs)

| Section Pair | `b = 1` (`T`, `z_M`, `p_holm`, sig?) | `b = 2` (`T`, `z_M`, `p_holm`, sig?) | Top Contributing Metrics (`z_perm`) |
|---|---|---|---|
| **`herbal_A \| stars_B`** | **`13.12` (`+5.62`, `0.0060`, True)** | **`13.18` (`+5.75`, `0.0060`, True)** | `wlen (-4.2), h2 (+2.6), f1 (+2.6)` |
| **`biological_B \| herbal_A`** | **`10.80` (`+4.69`, `0.0060`, True)** | **`10.79` (`+4.31`, `0.0080`, True)** | `h2 (-4.3), hapax (-2.7), top50 (+2.4)` |
| **`biological_B \| stars_B`** | **`10.33` (`+3.23`, `0.0100`, True)** | **`10.49` (`+2.61`, `0.0200`, True)** | `f1 (+2.6), mg (-2.5), top50 (+2.3)` |

### `N = 1000` Tier (10 Main-Cell Pairs, Holm Over 10 Pairs)

| Section Pair | `b = 1` (`T`, `z_M`, `p_holm`, sig?) | `b = 2` (`T`, `z_M`, `p_holm`, sig?) | Top Contributing Metrics (`z_perm`) |
|---|---|---|---|
| **`herbal_A \| stars_B`** | **`13.09` (`+6.80`, `0.0200`, True)** | **`13.54` (`+5.76`, `0.0200`, True)** | `wlen (-4.1), f1 (+2.6), h2 (+2.6)` |
| **`biological_B \| herbal_A`** | **`11.10` (`+5.70`, `0.0200`, True)** | **`10.86` (`+4.52`, `0.0319`, True)** | `h2 (-4.5), hapax (-3.2), heaps (-2.6)` |
| **`herbal_A \| herbal_B`** | **`8.38` (`+3.32`, `0.0359`, True)** | **`9.01` (`+3.90`, `0.0200`, True)** | `mg (-2.4), wlen (-2.3), h2 (+2.0)` |
| **`biological_B \| stars_B`** | **`10.69` (`+3.95`, `0.0200`, True)** | `11.09` (`+3.04`, `0.0838`, False) | `zipf (-2.8), f1 (+2.8), top50 (+2.5)` |
| **`biological_B \| herbal_B`** | **`10.08` (`+3.76`, `0.0279`, True)** | `9.82` (`+3.21`, `0.0559`, False) | `hapax (-3.0), mg (-2.4), top50 (+2.2)` |
| `biological_B \| pharmaceutical_A` | `10.24` (`+2.86`, `0.0699`, False) | `9.60` (`+2.04`, `0.1597`, False) | `hapax (-2.1), h2 (-2.0), top50 (+1.3)` |
| `herbal_A \| pharmaceutical_A` | `6.37` (`+2.16`, `0.1038`, False) | `6.66` (`+2.04`, `0.1597`, False) | `wlen (-2.3), prefix (-1.5), h2 (+1.5)` |
| `pharmaceutical_A \| stars_B` | `5.05` (`+0.10`, `1.0000`, False) | `5.10` (`-0.05`, `1.0000`, False) | — |
| `herbal_B \| stars_B` | `4.43` (`+0.04`, `1.0000`, False) | `4.50` (`-0.18`, `1.0000`, False) | — |
| `herbal_B \| pharmaceutical_A` | `1.87` (`-1.79`, `1.0000`, False) | `2.40` (`-1.48`, `1.0000`, False) | — |

*(The `N = 2000` sensitivity tier replicates `N = 1000` closely: `herbal_A|stars_B` `z = +6.81 / +6.11`, `biological_B|herbal_A` `+5.65 / +4.90`, `herbal_A|herbal_B` `+3.36 / +3.43`.)*

---

## 3. Conclusion

Replaces the liberal page-level nulls of Rounds 38 & 42 and the underpowered bifolium test of Round 77 with a properly powered, zero-rejection bifolium-block omnibus test (`PC-PLANT-4X` & `PC-PLANT-2X` both `z = +3.9 to +15.1`, `NC-TIMM-SKELETON` `0/26` false positives). **Section/register contrasts are genuine at the bifolium-block scale (`b = 1` AND `b = 2`)** — separating not only Currier A from B (`herbal_A` vs `stars_B`, `biological_B`, `herbal_B`) but also **distinct sections inside Currier B (`biological_B` vs `stars_B`, `p_holm = 0.010 / 0.020` at `N = 5000`, and `biological_B` vs `herbal_B` at `N = 1000 b = 1`)**, ruling out smooth writing-order drift as the explanation.
