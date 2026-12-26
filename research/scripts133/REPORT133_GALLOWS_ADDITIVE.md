> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 133 Report: Gallows as Additive Strokes — Registered Difference Images Per Hand (`#296`)

- **Issue**: `source issue #296` (Review 1, Proposal 9; replaces the failed `d`-template instrument of Rounds 61/61b/61c)
- **Preregistration**: `scripts133/PREREG133_GALLOWS_ADDITIVE.md`
- **Controls Pilot**: `scripts133/1331_controls_pilot.py` → `results133/controls_pilot133.json` (**`ALL CONTROLS PASS: True`**)
- **Voynich Run**: `scripts133/1332_run_voynich.py` → `results133/gallows_additive133.json`
- **Scope**: Purely geometric and morphological stroke measurement. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict: **`NOT_SINGLE_ADDITIVE_STROKE (FALSIFIED)`** — Length Ordering Holds (`k < t, f < p`), But `p - f` Does NOT Register Onto `t - k` in Any Hand (`IoU = 0.123–0.236` vs Random-Pair Null `0.218 ± 0.055`)

Using native x-height (`XH = 48 px`) fixed-scale registration across **both** real clean Round-22/95 per-hand crops (Track A) and visually curated Font v3 per-hand & unified masters (Track B, read-only), validated against blind positive and negative controls before scoring gallows:

1. **Blind controls pass 3/3 with dramatic separation**:
   - **`PC-CISTERCIAN`** (`20` medieval Cistercian additive numeral quads with handwriting jitter): `100%` length ordering, `mean contain = 0.993`, **`mean IoU_diff = 0.859`** (`min = 0.631`, `soft F1 = 0.981`).
   - **`PC-VOY-ADD`** (`20` real non-gallows Voynich glyph pairs + a common added stroke): `mean contain = 1.000`, **`mean IoU_diff = 0.938`** (`min = 0.763`, `soft F1 = 0.981`).
   - **`NC-RAND-PAIRS`** (`100` mutually distinct non-gallows Voynich quads with matched `L(A1) < L(B1)` and `L(A2) < L(B2)`): **`mean IoU_diff = 0.2175 ± 0.0548`** (`p95 = 0.3229`, `max = 0.3919`, `soft F1 = 0.417`).
2. **Real Voynich Gallows (`k, t, f, p`)**:
   - **Length ordering & base containment DO hold**: `L(k) < L(t)` AND `L(f) < L(p)` hold in pooled real crops (`243 < 287`, `207 < 394`), Hands 1–3, and **6/6** curated Font v3 masters (unified + Hands 1–5), with strong base containment of `k` inside `t` (`0.83–0.94`) and moderate containment of `f` inside `p` (`0.56–0.87`).
   - **Difference-image registration FAILS completely in EVERY hand and BOTH tracks**:
     - **Track A (Real clean crops)**: pooled `IoU_diff(p - f, t - k) = 0.233` (`p = 0.317`), Hand 1 `0.167` (`p = 0.852`), Hand 2 `0.225` (`p = 0.396`), Hand 3 `0.183` (`p = 0.713`), Hand 5 `0.084` (`p = 1.000`).
     - **Track B (Curated Font v3 masters — immune to Round-22 `0.79` label purity)**: unified **`0.189`** (`p = 0.644`), Hand 1 **`0.123`** (`p = 0.980`), Hand 2 **`0.197`** (`p = 0.614`), Hand 3 **`0.208`** (`p = 0.495`), Hands 4–5 **`0.236`** (`p = 0.307`).
     - **Transposed pairing (`p - t` vs `f - k`, checking if the shared addition is the plume/loop instead of the second leg)**: even lower across every hand (`IoU_diff = 0.098–0.206`, `p = 0.515–1.000`).

**Conclusion**: Although `t` and `p` carry more stroke length than `k` and `f`, the four gallows are **NOT** constructed by applying a single shared additive stroke (`p - f ≠ t - k`, and `p - t ≠ f - k` — every hand sits right at the random-letter-pair baseline `0.218`).

---

## 1. Blind Controls Pilot (`1331_controls_pilot.py`)

| Control | Quads (`n`) | Length Order | Mean Contain | Mean `IoU_diff` (`min / p95`) | Mean Soft F1 | Gate |
|---|---:|---:|---:|---:|---:|---|
| **`PC-CISTERCIAN`** | 20 | `1.000` | `0.993` | **`0.859`** (`min 0.631`) | `0.981` | **PASS** |
| **`PC-VOY-ADD`** | 20 | `1.000` | `1.000` | **`0.938`** (`min 0.763`) | `0.981` | **PASS** |
| **`NC-RAND-PAIRS`** | 100 | `1.000` | `0.743` | **`0.218 ± 0.055`** (`p95 0.323`) | `0.417` | **PASS** |

---

## 2. Real Voynich Results (`1332_run_voynich.py`)

*Data coverage & purity audit*: Track A uses clean Round-22/95 crops from the `90` aligned pages (`~0.79` raw Round-22 label purity; Hands 1 & 2 have `>= 8` clean crops for all four gallows: Hand 1 `k=20, t=20, f=8, p=33`; Hand 2 `k=19, t=17, f=19, p=31`; Hand 3 `f=3, p=9`; Hand 5 `f=1, p=2`). Track B cross-checks against the visually audited Font v3 per-hand and unified masters (note: Font v3 falls back to unified `f`/`p` where a hand lacked enough isolated crops, which is why `L(f)=231, L(p)=353` across Hands 1–5 in Track B while `k` and `t` vary per hand).

### Track A — Real Clean Per-Hand Crops (`XH = 48 px` native scale)

| Subset | `L(k, t, f, p)` (px) | `k<t, f<p` | `contain(k∈t, f∈p)` | `IoU(p-f, t-k)` (`F1`, `p_NC`) | `IoU(p-t, f-k)` (`p_NC`) |
|---|---|---|---:|---:|---:|
| **Pooled (all hands)** | `(243, 287, 207, 394)` | `True, True` | `(0.93, 0.87)` | **`0.233`** (`0.444`, `0.317`) | `0.161` (`0.901`) |
| **Hand 1** (`n>=8`) | `(369, 439, 392, 560)` | `True, True` | `(0.91, 0.66)` | **`0.167`** (`0.335`, `0.852`) | `0.098` (`1.000`) |
| **Hand 2** (`n>=8`) | `(225, 359, 330, 406)` | `True, True` | `(0.83, 0.56)` | **`0.225`** (`0.434`, `0.396`) | `0.206` (`0.515`) |
| Hand 3 (`n_f=3`) | `(391, 407, 323, 346)` | `True, True` | `(0.40, 0.61)` | `0.183` (`0.389`, `0.713`) | `0.129` (`0.970`) |
| Hand 5 (`n_f=1`) | `(278, 224, 340, 1064)` | `False, True` | `(0.51, 0.59)` | `0.084` (`0.206`, `1.000`) | `0.126` (`0.980`) |

### Track B — Curated Font v3 Per-Hand & Unified Masters (Read-Only)

| Master Set | `L(k, t, f, p)` (px) | `k<t, f<p` | `contain(k∈t, f∈p)` | `IoU(p-f, t-k)` (`F1`, `p_NC`) | `IoU(p-t, f-k)` (`p_NC`) |
|---|---|---|---:|---:|---:|
| **Unified (`VoynichWorkshop`)** | `(255, 268, 231, 353)` | `True, True` | `(0.89, 0.70)` | **`0.189`** (`0.317`, `0.644`) | `0.143` (`0.951`) |
| **Hand 1** | `(255, 313, 231, 353)` | `True, True` | `(0.88, 0.70)` | **`0.123`** (`0.261`, `0.980`) | `0.164` (`0.881`) |
| **Hand 2** | `(176, 233, 231, 353)` | `True, True` | `(0.85, 0.70)` | **`0.197`** (`0.392`, `0.614`) | `0.193` (`0.634`) |
| **Hand 3** | `(200, 283, 231, 353)` | `True, True` | `(0.84, 0.70)` | **`0.208`** (`0.397`, `0.495`) | `0.193` (`0.634`) |
| **Hand 4** | `(218, 268, 231, 353)` | `True, True` | `(0.94, 0.70)` | **`0.236`** (`0.448`, `0.307`) | `0.181` (`0.723`) |
| **Hand 5** | `(218, 268, 231, 353)` | `True, True` | `(0.94, 0.70)` | **`0.236`** (`0.448`, `0.307`) | `0.181` (`0.723`) |

Every single measurement across both tracks sits squarely inside the random-quad distribution (`0.218 ± 0.055`, `p >= 0.307`), cleanly resolving `#296`.
