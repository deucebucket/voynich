> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 120 — Wave-3 Proposal E: `f67r2` Outer Tick-Border Census & `f67r1` Ring Unrolling

- **Date:** 2026-11-24
- **Preregistration:** `scripts120/PREREG120_F67R_RING_UNROLL.md` (executing Proposal E from `PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx` using `unroll_ring.py`)
- **Code & Data:** `scripts120/1201_f67r_ring_unroll.py` -> `results120/f67r_ring_unroll.json`, `results120/f67r2_audit_strip.jpg`, `results120/f67r2_unrolled.jpg`, `results120/f67r1_unrolled.jpg`
- **Strict scope:** Purely physical, geometric, and statistical measurements on the high-resolution Beinecke bifolio scan `0121-f67r.jpg` (`4972 × 3738` px) and ZL EVA transcriptions. Zero decipherment claims, zero assigned meanings, zero translations.

---

## 1. Headline Verdict

**Controls Certified (`100% PASS`); Structured Tally / Sector / Lunar Alignment FALSIFIED (`structured_tally_or_alignment_supported = false`).**

1. **Physical Folio Clarification:** Direct pixel inspection of `0121-f67r.jpg` shows that the alternating vertical-bar, circlet/dot, and chevron outer border (`-|||-`, `::`, `<<<<`) is physically on **`f67r2`** (right panel of the bifolio, paired with 12 red-ink outer labels, 12 radial sectors, and 12 alternating red/yellow crescent moons), whereas **`f67r1`** (left panel) has a single plain circular outline around 3 concentric text rings (`37 / 41 / 31` words) and 12 radial labels (`@Ri`) with **no** tick-border. Both panels were unrolled and tested.
2. **Controls Pass (`E1_controls_pass = true`, `E2_controls_pass = true`):**
   - Masked harmonic positive controls ($\sigma = 1.5^\circ$): planted **`N = 12`** (`R = 0.9739` vs null `0.2573`, `z = +5.48`, `p_holm = 0.0008`), planted **`N = 30`** (`R = 0.7602` vs null `0.1665`, `z = +7.03`, `p_holm = 0.0008`).
   - Masked harmonic negative control (random decorative clusters): `min p_holm = 0.2880`.
   - Rigid-rotation spoke-alignment positive control (`±1.5°`): `obs = 0.931°` vs null `7.766°` (`p = 0.0005`); negative control: `obs = 2.050°` vs `2.812°` (`p = 0.0944`).
3. **`f67r2` Outer Border Is Uncoupled from 12 Sectors, Lunar/Degree Divisions, and Red Labels:**
   - **Test E1 (Harmonics `N ∈ {12, 24, 28, 29, 30, 36, 48, 60}`):** NULL across all 8 harmonics for inter-cluster separators (`min p_holm = 1.0000`; `N=12` `p_raw = 0.3069`, `N=28` `0.7120`, `N=29` `0.4596`, `N=30` `0.4040`) and individual vertical ticks (`min p_holm = 0.2008` at `N=48`; `N=12` `0.3580`, `N=30` `0.8121`).
   - **Test E2 (Alignment to 12 Inner Radial Spokes):** NULL under 10,000 rigid circular rotations (`spoke -> separator`: `3.200°` vs null `2.557°`, `z = +1.04`, `p_raw = 0.8689`, `p_holm = 1.0000`; `separator -> spoke`: `p_holm = 1.0000`; `spoke -> cluster_start`: `p_holm = 1.0000`). Spoke extensions visually cut through the interiors of comb hatches and chevron bands rather than landing on separators.
   - **Test E3 (Alignment & Covariation with 12 Red-Ink Outer Labels `f67r2:1–12`):** NULL across starts (`1.829°` vs `2.568°`, `p_raw = 0.1310`, `p_holm = 0.7859`), edges (`p_holm = 1.0000`), midpoints (`p_holm = 1.0000`), and label-span vs. tick-count correlation (Spearman $\rho = +0.362$, `p = 0.2497`).
   - **Threshold Sensitivity Sweep (5 configs, `159–275` ticks, `35–74` separators):** `min_harmonic_p_holm >= 0.9955` and `spoke_to_sep_p >= 0.3638` across every single setting.
   - **Test E4 (`f67r1` Concentric Text Ring):** Outer-ring word gaps (`32` detected valleys) vs. 12 radial spokes: `obs = 7.733°` vs null `9.218°` (`z = -1.51`, `p = 0.0748`, NULL at $\alpha = 0.05$).

---

## 2. Physical Census of `f67r2` Outer Border (`r_mean = 1175.8 px`, `98.2%` unclipped)

| Measure | Observed Value | Notes |
|---|---|---|
| Wheel center (panel / full scan px) | `(1220.0, 1488.0)` / `(3670.0, 1488.0)` | Concentric gradient optimization (`score = 0.9326`) |
| Tracked border radius `r(θ)` | mean `1175.8` px (`1163.3–1188.2`) | 2nd-order harmonic radial fit |
| Inner radial spokes detected | **12 / 12** | Gaps: mean `30.00°`, SD `4.92°` (`22.1°–39.8°`) |
| Red-ink outer labels detected (`Lab a*`) | **12 / 12** | Exact 1-to-1 match: 1 red label per radial sector |
| Vertical tick strokes (`thr = 12.5`) | **222** | Inter-tick spacing: median `0.80°`, mean `1.57°`, CV `1.519` |
| Contiguous tick clusters (`gap ≤ 1.3°`) | **59** (`55` unclipped separators) | Size: min `1`, median `2.0`, mean `3.76`, max `21`, SD `4.16` |
| Unclipped per-sector tick counts (`10` sectors) | mean `20.0`, SD `9.98`, CV `0.499` | Range `1–36` (`7–36` excluding gutter-faded Sector 10) |

### Visual Motif Structure Along the Unrolled `f67r2` Perimeter (`results120/f67r2_audit_strip.jpg`)
Inspection of the straightened border shows continuous freehand ornamental variation across quadrants rather than a uniform counting scale:
- **`0°–30°` (Sector 1):** short bar groups separated by vertical circlet pairs (`-||||- : -|||- : -||||-`).
- **`30°–75°` (Sectors 2–3):** shifts to diagonal chevron/feathered hatching (`<<<<<<`) interspersed with dotted zones and short cross-barred stacks.
- **`100°–160°` (Sectors 4–5):** wide, dense comb/ladder hatch blocks (`12–21` closely packed vertical strokes) separated by short `-|||-` and circlet `:` / `:::` gaps.
- **`180°–225°` (Sector 7):** a locally regular repeating motif `-||- : -||- : -||- : -||- : -||- : -||- : -||-` (~7 consecutive repetitions of paired bars with horizontal crossbar and hollow circlets).
- **`255°–295°` (Sectors 9–10):** the bifolio gutter crease and parchment darkening abrade the outer border ink, reducing contrast.
- **`305°–360°` (Sectors 11–12):** returns to wide comb/ladder blocks (`10–13` strokes) followed by a short `-|-` and chevron band (`355°–360°`).

---

## 3. Preregistered Test Tables (`seed = 12001`, `10,000` permutations)

### Test E1 — Masked Harmonic Periodicity (`f67r2`)

| Target `N` | Separators `R_N` | Sep Null Mean | Sep `p_raw` | Sep `p_holm` | Ticks `R_N` | Tick `p_raw` | Tick `p_holm` |
|---:|---:|---:|---:|---:|---:|---:|---:|
| **12** | 0.1473 | 0.1195 | 0.3069 | 1.0000 | 0.0691 | 0.3580 | 1.0000 |
| **24** | 0.1070 | 0.1201 | 0.5369 | 1.0000 | 0.0582 | 0.4693 | 1.0000 |
| **28** | 0.0779 | 0.1189 | 0.7120 | 1.0000 | 0.0476 | 0.6036 | 1.0000 |
| **29** | 0.1205 | 0.1207 | 0.4596 | 1.0000 | 0.0965 | 0.1321 | 0.9246 |
| **30** | 0.1298 | 0.1201 | 0.4040 | 1.0000 | 0.0314 | 0.8121 | 1.0000 |
| **36** | 0.1428 | 0.1190 | 0.3208 | 1.0000 | 0.0686 | 0.3586 | 1.0000 |
| **48** | 0.1069 | 0.1193 | 0.5376 | 1.0000 | 0.1281 | 0.0251 | 0.2008 |
| **60** | 0.1832 | 0.1199 | 0.1589 | 1.0000 | 0.0741 | 0.2971 | 1.0000 |

### Tests E2, E3 & E4 — Rigid Circular Rotation Alignment

| Test | Observed Mean Min Dist | Null Mean ± SD | `z` | `p_raw` | `p_holm` |
|---|---:|---:|---:|---:|---:|
| `E2` `f67r2` spokes → border separators | `3.200°` | `2.557° ± 0.618°` | `+1.04` | 0.8689 | 1.0000 |
| `E2` `f67r2` border separators → spokes | `8.066°` | `7.701° ± 0.591°` | `+0.62` | 0.6693 | 1.0000 |
| `E2` `f67r2` spokes → cluster starts | `2.767°` | `2.418° ± 0.474°` | `+0.74` | 0.7531 | 1.0000 |
| `E3` `f67r2` red-label starts → separators | `1.829°` | `2.568° ± 0.639°` | `-1.16` | 0.1310 | 0.7859 |
| `E3` `f67r2` red-label edges → separators | `2.531°` | `2.566° ± 0.378°` | `-0.09` | 0.4744 | 1.0000 |
| `E3` `f67r2` red-label midpoints → separators | `2.992°` | `2.565° ± 0.598°` | `+0.71` | 0.7509 | 1.0000 |
| `E4` `f67r1` 12 spokes → outer-ring word gaps | `7.733°` | `9.218° ± 0.985°` | `-1.51` | 0.0748 | — |

### Sensitivity Sweep (`f67r2`)

| `thr` | `cluster_gap_deg` | Ticks | Clusters | Separators | `min_harmonic_p_holm` | `spoke_to_sep_p` |
|---:|---:|---:|---:|---:|---:|---:|
| 11.0 | 1.1° | 275 | 78 | 74 | 1.0000 | 0.8891 |
| **12.5** | **1.3°** | **222** | **59** | **55** | **1.0000** | **0.8451** |
| 12.5 | 1.6° | 222 | 47 | 43 | 0.9955 | 0.9680 |
| 14.5 | 1.3° | 177 | 47 | 44 | 1.0000 | 0.6902 |
| 15.5 | 1.6° | 159 | 37 | 35 | 1.0000 | 0.3638 |

---

## 4. Caveats & Interpretation Boundaries
- **Gutter abrasion in Sectors 9–10 (`~255°–295°`):** Parchment darkening/folding across the bifolio gutter attenuates faint border strokes in Sector 10 (`ticks = 1`). Even outside the gutter across the 10 crisp sectors, tick counts still vary by `>5×` (`7` to `36` ticks/sector; `3.17` to `9.96` ticks per `10°`), and visual inspection of `results120/f67r2_audit_strip.jpg` confirms the motif changes freehand from comb hatches to chevrons to repeating `-||- :` pairs without locking to the 12 spokes.
- **No meaning or decipherment claimed:** This round tests only whether the `f67r2` outer border exhibits regular angular periodicity (`12 / 28 / 29 / 30 / 36 / 48 / 60`) or geometric phase-locking to the 12 radial sectors or 12 red outer labels. Under certified controls, both are falsified; the border behaves geometrically as a freehand ornamental hatching/dot rim.
