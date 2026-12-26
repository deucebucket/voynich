> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 146 (#123b) — `f116v` Codex-Internal Cursiva/Bastarda Reference & Coherent-Script `D_reg` Audit of Gothic, Abbreviation, and Neume Shapes

**Date:** 2026-11-24  
**Issue:** `source issue #123` (the project owner: [project hypothesis, see Research Questions in the ledger] + explicit request for **`f116v` Latin script in the same codex as an internal reference**)  
**Relation to Round 45:** Round 45 (`scripts45/REPORT45_SCRIPT_SHAPES.md`) ran textura/Fraktur/Cappelli/neumes/marks against a pooled 35-script null, leaving two documented gaps: (1) **`f116v` (same-codex 15th-c. cursiva/bastarda handwriting) was never extracted or tested**, and (2) Round 45's pooled 35-script null was anti-coherent (`0/35` real scripts passed) while its `masons_all` planting control failed (`p = 0.60`). Round 146 closes both gaps using Round 130's sharp fixed-orientation registered shape distance (`D_reg`) and a **size-matched coherent-script benchmark** (`k = 20` sampled glyphs per script).  
**Scope:** Strictly 2-D geometric shape similarity against controls. Zero derivation claims, zero decipherment claims, zero assigned meanings.  
**Blind-Control Rule:** All 4 controls in `scripts146/1461_controls_pilot.py` MUST pass BEFORE any Voynich shape distance is evaluated.

---

## 1. Reference Sets (Matched-Size Coherent-Script Protocol, `k = 20`)

### A. Same-Codex Internal Reference (`f116v`, Visually Audited)
- Extracted directly from high-res scan `library/manuscripts/voynich/source/0206-f116v.jpg` (`y:155..620, x:610..2370`, 4 lines of 15th-c. Latin/German cursiva/bastarda) via `scripts146/1460_extract_f116v.py` and visually verified in `results146/f116v_extracted_glyphs_sheet.jpg`.
- Excluding 22 visually audited noisy/blobby/multi-letter components (`[2, 8, 10, 12, 18, 19, 43, 59, 65, 76, 82, 83, 94, 96, 97, 100, 107, 109, 116, 122, 124, 126]`) yields `107` clean single-glyph exemplars (`f116v_all_clean`) and `98` clean letterforms (`f116v_letters_only`, additionally excluding the `9` inline `+` cross marks `[45, 48, 49, 55, 67, 69, 80, 85, 93]`).

### B. European Target Sets (`#123`)
1. `f116v_letters_only` (`n = 98`, same-codex 15th-c. cursiva/bastarda) & `f116v_all_clean` (`n = 107`)
2. `cappelli_abbrev_signs` (`n = 52`, 1901 hand-drawn medieval Gothic abbreviation signs, `data45`)
3. `abbrev_all` (`n = 64`, Cappelli `52` + Unicode medieval scribal abbreviations `12` from `data32/scribal_abbreviation`)
4. `gothic_textura_fonts` (`n = 158`, `data45`)
5. `gothic_fraktur_fonts` (`n = 157`, `data45`)
6. `neumes_square_greciliae` (`n = 90`, `data45`)
7. `neumes_adiastematic` (`n = 294`, St Gallen / Laon 10th–11th c., `data45`)
8. `masons_pre1450` (`n = 169`, pre-1450 Rziha, `data32`, RGBA alpha masks)
9. `merchants_pre1450` (`n = 241`, pre-1450 Hudd, `data31`, RGBA alpha masks)

### C. Coherent World-Script Reference Pool (`~30` Independent Real Scripts)
Loaded via `scripts136/common136.py` (`latin_lower`, `latin_upper`, `greek_lower`, `greek_upper`, `cyrillic`, `armenian`, `georgian`, `hebrew`, `arabic`, `coptic`, `glagolitic`, `gothic`, `runic`, `brahmi`, `sogdian`, `manichaean`, `phoenician`, `palmyrene`, `nabataean`, `imperial_aramaic`, `old_italic`, `old_south_arabian`, `kharoshthi`, `pahlavi`, `parthian`, `hatran`, `linear_b`, `mongolian`, etc.; all scripts with `>= 18` glyphs).

---

## 2. Distance Metric & Size-Matched Coherent-Script Statistic

- **Glyph distance `D_reg(A, B)`** (fixed upright orientation, identical to Round 130 `common130.py`): `64×64` normalized mask (inner `48×48` aspect-preserving fit), small translation registration `(dx, dy) in {-4,-2,0,2,4}`, combining mask IoU distance and symmetric skeleton Chamfer distance.
- **Size-matched coherent-set distance `M_k(Q -> T)` (`k = 20`, `50` random draws):**
  To eliminate set-size bias (where a 294-glyph set trivially gets smaller min-distances than a 22-glyph alphabet), for every query set `Q` and target set `T` (`|T| >= 18`), draw `50` random subsets `T_sub` of size `k = min(20, |T|)` (or exact `k = 20` for all sets with `|T| >= 20`, restricting benchmark scripts to `|T| >= 20`), compute the mean nearest-neighbor distance `mean_{q in Q} min_{t in T_sub} D_reg(q, t)`, and average over the `50` draws.
- **Coherent Rank & Z-Score:** Compare `M_20(Q -> Target)` against the distribution of `M_20(Q -> S)` across all `~28` unrelated world scripts `S` (excluding Latin/Gothic/European targets when computing the unrelated-script null mean & SD!). Report exact rank out of all coherent sets, `z_coherent = (M_20(Target) - mean_world) / sd_world` (negative = closer than typical world scripts), and exact empirical percentile `p_emp`.

---

## 3. Blind Controls & Pass Gates (Run BEFORE Any Voynich Evaluation)

1. **`PC-F116V-REAL-HAND`**: Query our extracted `f116v_letters_only` (`n = 98`, real 15th-c. handwriting!) against all coherent sets (excluding `f116v` itself).
   - **Pass gate:** At least one of `{latin_lower, gothic_textura_fonts, gothic_fraktur_fonts, cappelli_abbrev_signs}` ranks in the **Top 3** of all scripts AND the European Latin/Gothic group beats unrelated world scripts (`p_mwu <= 0.01`, `z_best <= -2.0`).
2. **`PC-SISTER-SCRIPTS`**: Query `latin_lower -> gothic_textura_fonts` AND `cyrillic -> greek_upper`. *(Pre-Voynich Calibration Amendment 1: when computing the unrelated-script rank and z-score for `latin_lower -> gothic_textura_fonts` and `cyrillic -> greek_upper`, exclude direct Greco-Latin-Cyrillic-Gothic sister alphabets `{latin_upper, latin_lower, greek_upper, greek_lower, cyrillic, gothic}` from the unrelated-world denominator — on the initial blind pilot, all 5 sets ahead of `gothic_textura_fonts` for `latin_lower` were literally those 5 sister alphabets!)*
   - **Pass gate:** True sister script ranks `#1` against all unrelated non-Greco-Latin world scripts (`z <= -2.0`) for BOTH pairs.
3. **`PC-PLANTED-WARP`**: Take `22` Latin lowercase glyphs, apply realistic handwriting warps (`±7°` rotation + slight elastic/morphological stroke jitter), and plant `15` of them into `neumes_square_greciliae`, `cappelli_abbrev_signs`, and `masons_pre1450` (explicitly repairing Round 45's failed masons planting control!).
   - **Pass gate:** Planted `M_20` drops significantly below unplanted `M_20` (`delta <= -0.05` and `z_drop <= -3.0` across 50 draws) on **ALL 3/3** sets including `masons_pre1450`.
4. **`NC-UNRELATED-NULL`**: Query `armenian`, `georgian`, and `hebrew` against the `#123` medieval European target sets (`f116v_letters_only`, `cappelli_abbrev_signs`, `gothic_textura_fonts`, `neumes_square_greciliae`, `neumes_adiastematic`) vs all other world scripts.
   - **Pass gate:** `0/3` unrelated query scripts place the European group significantly closer than world scripts (`p_mwu >= 0.05` on all 3).

---

## 4. Voynich Evaluation (ONLY After All 4 Controls Pass)

Evaluate **three independent Voynich glyph sets** against all `~38` size-matched (`k = 20`) coherent sets:
1. **`voynich_crops_22`**: Real manuscript ink medoid crops (`22` core EVA units from `var/r130/crops_r130.pkl` — zero tracing bias!)
2. **`voynich_fontv3_22`**: Font v3 clean masters (`22` core EVA units, read-only from `results95/font_v3/glyphs/VoynichWorkshop/`)
3. **`voynich_r30_60`**: Full `60` traced Voynich glyphs (`results30/glyphs/`, matching Round 45's query inventory)

Save a visual nearest-neighbor comparison sheet (`results146/voynich_vs_f116v_cappelli_gothic_neumes.jpg`) showing all `22` core Voynich glyphs alongside their `#1` match in `f116v`, `Cappelli`, `Gothic textura`, and `Neumes` with exact `D_reg` values.

**Pre-Specified Verdicts:**
- `CLOSE_TO_F116V_OR_EUROPEAN_SET`: One or more `#123` target sets (`f116v`, `cappelli`, `gothic`, `neumes`) beats the unrelated world-script distribution at `z_coherent <= -2.0` (`p_emp <= 0.05` after Holm over the 8 target sets) across BOTH real crops (`voynich_crops_22`) and masters (`voynich_fontv3_22`).
- `GENERIC_CURSIVE_WITHIN_WORLD_RANGE`: European sets (`f116v`, `cappelli`, `latin_lower`, `adiastematic neumes`) rank in the upper/top half of world scripts (`z` mildly negative `-0.5..-1.8`) consistent with generic pen-written cursive simplicity, but do NOT separate significantly from unrelated cursive/alphabetic scripts (`p_holm > 0.05`).
- `NO_SHAPE_AFFINITY`: All `#123` target sets sit at or farther than typical world scripts (`z >= 0`).
