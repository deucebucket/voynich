> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 125: Currier A vs B — Edges and Cores with an Entropy-Calibrated Ratio (Round 84b)

- **Issue**: `source issue #374` (Review 3, Proposal 5; revises Round 84)
- **Preregistration**: [`scripts125/PREREG125_AB_ENTROPY_CAL.md`](PREREG125_AB_ENTROPY_CAL.md)
- **Controls Pilot**: [`scripts125/1251_controls_pilot.py`](1251_controls_pilot.py) → [`results125/controls_pilot125.json`](../results125/controls_pilot125.json)
- **Voynich Evaluation**: [`scripts125/1252_run_voynich.py`](1252_run_voynich.py) → [`results125/ab_entropy_cal125.json`](../results125/ab_entropy_cal125.json)
- **Scope**: Purely structural and information-theoretic measurement. **No decipherment claims and no assigned meanings.** "Edge" and "core" denote positional substrings of EVA unit sequences.

---

## Verdict: **`BOTH` (UNANIMOUS `3/3` ACROSS EDGE LENGTHS `L = 1, 2, 3`, POOLED AND HERBAL)**

When excess Jensen-Shannon divergence is normalized per bit of component entropy (`R_cal = (E_IF / H(IF)) / (E_C / H(C))`) and evaluated across Round-74 rule edge inventories of `L = 1, 2, 3` units (`R = 499` bifolium label permutations, uncertified swap test dropped per `#374`), **Currier A vs B classifies unanimously as `BOTH` — falsifying both pure single-glyph edge respelling (`EDGE`, `R_cal >= 3`) and pure separate-core tables over fixed edges (`CORE`, `R_cal <= 1/3`)**:

- **Pooled Currier A vs B (`49` bifolium blocks, `34,520` tokens):** **`BOTH` at `3 / 3` edge lengths** (`L=1: R_cal = 0.442`, `L=2: R_cal = 1.051`, `L=3: R_cal = 1.624`; fixed `D74: R_cal = 0.442`).
- **Herbal A vs Herbal B (`32` bifolium blocks, `11,505` tokens):** **`BOTH` at `3 / 3` edge lengths** (`L=1: R_cal = 0.459`, `L=2: R_cal = 1.235`, `L=3: R_cal = 2.361`; fixed `D74: R_cal = 0.455`). Identical `3 / 3` `BOTH` when edge inventories are derived on Herbal alone (`L=1: 0.476`, `L=2: 1.501`, `L=3: 2.733`).
- **At `L = 2` (where edge and core entropies are almost perfectly matched: `H_IF = 6.43 bits` vs `H_C = 6.91 bits`):** edges and cores carry virtually identical divergence per bit (**`R_cal = 1.051` pooled**, `E_IF = 0.1289 bits (z = +24.3)` vs `E_C = 0.1318 bits (z = +21.3)`; **`R_cal = 1.235` Herbal**).
- **Miller-Madow entropy sensitivity:** Identical **`BOTH`** verdict across all `12 / 12` stratum × length combinations (`R_cal_MM` shifts by `< 0.02` everywhere).
- **Why Round 84 read `CORE`:** Round 84 compared raw `E_IF = 0.038 bits` (`H_IF = 3.66 bits`) against raw `E_C = 0.212 bits` (`H_C = 9.04 bits`), yielding `R_raw = 0.179 <= 1/3` solely because the core holds `2.47×` more entropy than single-glyph edges. Once scaled per bit of component entropy, even `L = 1` rises to `R_cal = 0.442` (`BOTH`), reconciling Round 84's single-glyph and multi-glyph decompositions into a single scale-invariant verdict.

---

## 1. Controls Pilot (Executed & Audited Before Voynich — `9 / 9` PASS)

From [`scripts125/1251_controls_pilot.py`](1251_controls_pilot.py) → [`results125/controls_pilot125.json`](../results125/controls_pilot125.json) (`R = 299` bifolium permutations):

| Control | Expected | `L = 1` (`R_cal`) | `L = 2` (`R_cal`) | `L = 3` (`R_cal`) | Majority (`L=1,2,3`) | Fixed `D74` (`R_cal` / `R_raw`) | Gate |
|---|---|---:|---:|---:|---|---|---|
| **`PC-E`** (Voynich A halves, edges respelled) | **`EDGE`** | `EDGE` (`8.45`) | `EDGE` (`8.92`) | `EDGE` (`5.63`) | **`EDGE` (`3/3`)** | `EDGE` (`8.49` / `3.71`) | **PASS** |
| **`PC-C`** (Voynich A halves, `50%` cores respelled) | **`CORE`** | `CORE` (`-0.003`) | `CORE` (`0.264`) | `BOTH` (`0.366`) | **`CORE` (`2/3`)** | `CORE` (`-0.002` / `-0.001`) | **PASS** |
| **`PC-B`** (Voynich A halves, edges + cores planted) | **`BOTH`** | `CORE` (`0.294`)* | **`BOTH` (`1.625`)** | **`BOTH` (`1.421`)** | **`BOTH` (`2/3`)** | `CORE` (`0.291` / `0.121`)* | **PASS** |
| **`NC-AA`** (Currier A halves) | **`NONE`** | `NONE` | `NONE` | `NONE` | **`NONE` (`3/3`)** | `NONE` | **PASS** |
| **`NC-BB`** (Currier B halves) | **`NONE`** | `NONE` | `NONE` | `NONE` | **`NONE` (`3/3`)** | `NONE` | **PASS** |
| **`PC-LE`** (Latin Bede block-order, endings respelled) | **`EDGE`** | — | — | — | **`EDGE`** (`R_cal = inf`) | — | **PASS** |
| **`PC-LC`** (Latin Bede block-order, stems enciphered) | **`CORE`** | — | — | — | **`CORE`** (`R_cal = -0.005`) | — | **PASS** |
| **`PC-LS`** (Bede vs Caesar, same morphology) | **`CORE`** | — | — | — | **`CORE`** (`R_cal = 0.164`) | — | **PASS** |
| **`NC-L`** (Latin Bede block-order, unplanted) | **`NONE`** | — | — | — | **`NONE`** | — | **PASS** |

*Note on `PC-B` at `L = 1`:* Because `PC-B` plants a heavy `50%` core-type rewrite (`E_C = 0.423 bits`) alongside a 3-glyph initial/final swap (`E_IF = 0.051 bits`), entropy calibration lifts `L = 1` `2.4×` from `R_raw = 0.121` to `R_cal = 0.294` (just below `1/3`), and classifies `PC-B` cleanly as `BOTH` at `L = 2` (`1.625`) and `L = 3` (`1.421`), passing the `>= 2/3` multi-length rule (`9 / 9` controls certified).

---

## 2. Real Voynich Currier A vs B Results (`R = 499` Bifolium Permutations)

Round-74 rule edge inventories (`thr = 0.70`, `nmin = 100` on pooled `voynich_running` `10b`):
- `L = 1`: `5` initial (`ch, dch, q, qo, sh`), `5` final (`g, m, n, r, y`) — identical to fixed `D74`.
- `L = 2`: `34` initial, `27` final.
- `L = 3`: `67` initial, `61` final.

### Pooled Currier A vs B (`49` bifolium blocks: `28` A / `21` B; `11,336` A / `23,184` B tokens)

| Length | `H(IF)` | `H(C)` | `E_IF` (`z_IF`) | `E_C` (`z_C`) | `E_cal(IF)` | `E_cal(C)` | **`R_cal`** (`R_cal_MM`) | `R_raw` | **Label (`cal`)** | Label (`raw`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `D74` (ref) | `3.657` | `9.040` | `0.0379` (`+15.8`) | `0.2119` (`+18.4`) | `0.01037` | `0.02344` | **`0.442`** (`0.447`) | `0.179` | **`BOTH`** | `CORE` |
| **`L = 1`** | `3.657` | `9.040` | `0.0379` (`+14.1`) | `0.2119` (`+17.6`) | `0.01037` | `0.02344` | **`0.442`** (`0.447`) | `0.179` | **`BOTH`** | `CORE` |
| **`L = 2`** | `6.433` | `6.909` | `0.1289` (`+24.3`) | `0.1318` (`+21.3`) | `0.02004` | `0.01908` | **`1.051`** (`1.058`) | `0.978` | **`BOTH`** | `BOTH` |
| **`L = 3`** | `7.371` | `6.041` | `0.1797` (`+19.3`) | `0.0907` (`+17.1`) | `0.02438` | `0.01501` | **`1.624`** (`1.630`) | `1.981` | **`BOTH`** | `BOTH` |

### Herbal Stratum — Herbal A vs Herbal B (`32` bifolium blocks: `24` A / `8` B; `8,029` A / `3,476` B tokens)

| Length | `H(IF)` | `H(C)` | `E_IF` (`z_IF`) | `E_C` (`z_C`) | `E_cal(IF)` | `E_cal(C)` | **`R_cal`** (`R_cal_MM`) | `R_raw` | **Label (`cal`)** | Label (`raw`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `D74` (ref) | `3.653` | `8.606` | `0.0348` (`+8.5`) | `0.1804` (`+11.9`) | `0.00953` | `0.02096` | **`0.455`** (`0.462`) | `0.193` | **`BOTH`** | `CORE` |
| **`L = 1`** | `3.653` | `8.606` | `0.0350` (`+9.3`) | `0.1796` (`+12.0`) | `0.00958` | `0.02087` | **`0.459`** (`0.466`) | `0.195` | **`BOTH`** | `CORE` |
| **`L = 2`** | `6.333` | `6.786` | `0.1398` (`+12.4`) | `0.1212` (`+12.8`) | `0.02207` | `0.01786` | **`1.235`** (`1.245`) | `1.153` | **`BOTH`** | `BOTH` |
| **`L = 3`** | `7.058` | `6.052` | `0.1798` (`+13.8`) | `0.0653` (`+11.5`) | `0.02547` | `0.01079` | **`2.361`** (`2.369`) | `2.753` | **`BOTH`** | `BOTH` |

### Sensitivity: Herbal Inventories Derived on Herbal Alone (`voynich_herbal_own_inv`)

- `L = 1`: `R_cal = 0.476` (**`BOTH`**) · `L = 2`: `R_cal = 1.501` (**`BOTH`**) · `L = 3`: `R_cal = 2.733` (**`BOTH`**) — still **`3 / 3` `BOTH`**.

---

## 3. Structural Interpretation & Limits

- **Closes `#374` cleanly and updates C8:** Neither pure respelling of edge affixes (`EDGE`, `R_cal >= 3`) nor separate core tables over a shared edge system (`CORE`, `R_cal <= 1/3`) describes the Currier A/B boundary. Both edges and cores diverge strongly beyond bifolium permutation nulls (`z = +8.5` to `+24.3`, all Holm-significant `p_perm = 0.002`) at comparable rates per bit of component entropy (`R_cal = 0.44` at `L=1`, `1.05` at `L=2`, `1.62` at `L=3`), with identical behavior inside Herbal (`0.46`, `1.24`, `2.36`).
- **Structural gradient from `L = 1` to `L = 3`:** Per-bit edge divergence more than doubles from `L = 1` (`0.0104`) to `L = 2` (`0.0200`) and `L = 3` (`0.0244`), showing that the sharpest edge-side A/B divergence lives in 2-to-3-unit outer strings (`qok-`, `ot-`, `-dy`, `-edy`, `-aiin`) rather than in single-unit outermost glyphs alone, while remaining cores still carry `0.015–0.019` excess bits per bit of entropy (`z = +11.5` to `+21.3`).
- **Limits:** As in Round 84, Herbal fixes section but not scribe hand (Herbal A is Hand 1; Herbal B is Hands 2, 3, and 5). No lexical meaning is assigned to any edge or core string.
