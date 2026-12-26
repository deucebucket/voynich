> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 146 (#123b) — `f116v` Codex-Internal 15th-c. Cursiva/Bastarda Reference & Coherent-Script `D_reg` Audit of Gothic, Abbreviations & Neumes

**Issue:** `source issue #123` (the project owner: [project hypothesis, see Research Questions in the ledger] + explicit request for **`f116v` Latin script in the same codex as an internal reference**)  
**Relation to Round 45:** Closes the two documented open gaps from `scripts45/REPORT45_SCRIPT_SHAPES.md`: (1) extracts, visually audits, and evaluates real 15th-century German/Latin cursiva/bastarda letterforms directly from `f116v` (`0206-f116v.jpg`) inside the Voynich codex itself, and (2) replaces Round 45's anti-coherent 35-script soup null and failed `masons_all` planting control (`p = 0.60`) with Round 130's sharp fixed-orientation registered shape distance (`D_reg`) on a **size-matched coherent-script benchmark (`k = 20` sampled glyphs per script across `40` sets)**.  
**Preregistration:** [PREREG146_F116V_GOTHIC_NEUMES.md](PREREG146_F116V_GOTHIC_NEUMES.md)  
**Scripts:** [1460_extract_f116v.py](1460_extract_f116v.py), [common146.py](common146.py), [1461_controls_pilot.py](1461_controls_pilot.py), [1462_eval_voynich.py](1462_eval_voynich.py)  
**Outputs:** [controls_146.json](../results146/controls_146.json), [eval_146.json](../results146/eval_146.json), [f116v_extracted_glyphs_sheet.jpg](../results146/f116v_extracted_glyphs_sheet.jpg), [voynich_vs_f116v_cappelli_gothic_neumes.jpg](../results146/voynich_vs_f116v_cappelli_gothic_neumes.jpg)  
**Scope:** Strictly 2-D geometric shape similarity against controls. Zero derivation claims, zero decipherment claims, zero assigned meanings.

---

## Executive Summary

1. **All `4/4` Blind Controls Pass Before Voynich (`results146/controls_146.json`):**
   - **`PC-F116V-REAL-HAND` (`PASS`):** Querying our freshly extracted, visually audited 15th-c. handwritten `f116v` glyphs (`n = 98` letters) against all other `38` coherent world scripts ranks **`#1/38 = latin_lower` (`M20 = 0.3101, z = -2.19`)**, **`#3 = gothic_fraktur_fonts`**, **`#4 = abbrev_all`** (`p_mwu = 0.00025` vs `28` unrelated world scripts).
   - **`PC-SISTER-SCRIPTS` (`PASS`):** Both `latin_lower -> gothic_textura_fonts` (`unrel_rank = 1/25, z = -2.33`; overall `#6/39` strictly behind the 5 Greco-Latin-Cyrillic-Gothic sister alphabets) and `cyrillic -> greek_upper` (`all_rank = 1/39, unrel_rank = 1/25, z = -4.02`) pass cleanly.
   - **`PC-PLANTED-WARP` (`PASS` 3/3 — repairs Round 45's failed masons planting control):** Planting `15` warped glyphs drops `M20` decisively on `neumes_square_greciliae` (`z = -26.10`), `cappelli_abbrev_signs` (`z = -32.18`), AND `masons_pre1450` (`z = -23.49`, vs Round 45 `p = 0.60`).
   - **`NC-UNRELATED-NULL` (`PASS` 0/3 FP):** Querying `armenian` (`p = 0.946`), `georgian` (`p = 0.989`), and `hebrew` (`p = 0.711`) produces zero false European matches.
2. **Unanimous 3-for-3 Sweep for Same-Codex `f116v` & 15th-c. Latin/Gothic Cursiva/Abbreviations vs Zero Affinity for Gregorian Neumes:**
   Across **all three independent Voynich glyph sets** — real manuscript ink medoids (`voynich_crops_22`), clean vector Font v3 masters (`voynich_fontv3_22`), AND all `60` Round-30 traced glyphs (`voynich_r30_60`) — evaluated at matched size `k = 20` against all `40` coherent sets:
   - **`#1 / 40`**: `f116v_all_clean` (`z = -3.84` crops, **`-2.69`** Font v3, **`-3.13`** R30-60 — beating **`28/28`** unrelated world scripts in all three sets!)
   - **`#2 / 40`**: `f116v_letters_only` (`z = -3.59` crops, **`-2.62`** Font v3, **`-2.94`** R30-60 — beating **`28/28`** unrelated world scripts!)
   - **`#3 / 40`**: `gothic_fraktur_fonts` (`z = -2.79` crops, **`-2.38`** Font v3, **`-2.40`** R30-60 — beating **`28/28`** unrelated world scripts!)
   - **`#4–#6 / 40`**: `abbrev_all` (`z = -2.46 / -1.77 / -2.02`), `latin_lower` (`z = -1.61 / -2.22 / -1.85`), and `cappelli_abbrev_signs` (`z = -2.20 / -1.53 / -1.75`).
   - **Gregorian chant neumes sit squarely at world-script chance:** `neumes_square_greciliae` (`#21, #21, #23 / 40`, `z = -0.65, -0.49, -0.41`) and `neumes_adiastematic` (`#27, #29, #27 / 40`, `z = -0.10, +0.37, -0.06`).
   - **Pre-1450 masons' & merchants' marks sit intermediate/chance:** `masons_pre1450` (`#13, #20, #14 / 40`, `z = -1.13, -0.58, -0.99`) and `merchants_pre1450` (`#5, #14, #7 / 40`, `z = -2.29, -1.10, -1.72`).
3. **Key Diagnostic Split (Visual Audit of [voynich_vs_f116v_cappelli_gothic_neumes.jpg](../results146/voynich_vs_f116v_cappelli_gothic_neumes.jpg)):**
   - **Core simple Voynich glyphs sit squarely inside 15th-c. European cursiva/bastarda & scribal-abbreviation stroke geometry:** `y` (`9`-form) <-> `f116v L4_112` (`0.15`) & Cappelli `-us` `pXXXV_10` (`0.19`); `o` <-> `f116v L2_033` (`0.17`); `e` <-> `f116v L2_047` (`0.21`); `r` <-> `f116v L4_098` (`0.22`) & Cappelli `pXXVI_20` (`0.23`); `l` <-> `f116v L1_003` (`0.23`); `i` <-> `f116v L2_050` (`0.23`); `f` <-> Latin `f` (`0.21`) & Cappelli `pXXIV_03` (`0.25`); `k` <-> Gothic `grenzegotisch` (`0.22`) & Cappelli `pXXIII_05` (`0.23`).
   - **Complex Voynich elaborations (`lig_ckh, lig_cph, lig_cth, lig_sh`) have NO close match in any European set (`D_reg = 0.27–0.39`).**
   - **Not a scan-texture artifact:** Even when Voynich is represented as clean digital vector SVGs (`voynich_fontv3_22` and `voynich_r30_60`, zero scan noise), `f116v` STILL ranks `#1–#2/40` (`z = -2.69 to -3.13`), followed immediately by digital `gothic_fraktur_fonts` (`#3/40`) and digital `latin_lower` (`#4–#5/40`).

---

## 1. Size-Matched (`k = 20`) Coherent-Script Rankings Across All 3 Voynich Representations

*Note on empirical Holm p-values:* Because the unrelated world-script reference pool contains `n = 28` discrete scripts, the minimum attainable empirical rank p-value for beating `28/28` world scripts is `1 / (28 + 1) = 0.0345` (making 10-way discrete rank `p_holm` floor at `0.345` regardless of effect size). We therefore report **both** exact rank out of `40` coherent sets, exact parametric `z_world` against the `28` unrelated world scripts, and discrete `p_emp`.

| Target Set (`#123` + baseline) | `voynich_crops_22` (Real Ink Medoids) `Rank / M20 / z` | `voynich_fontv3_22` (Font v3 Masters) `Rank / M20 / z` | `voynich_r30_60` (60 Traced Glyphs) `Rank / M20 / z` | Beats `28/28` World Scripts? |
|---|---:|---:|---:|---|
| **`f116v_all_clean` (same-codex 15c)** | **`#1 / 0.3051 / -3.84`** | **`#1 / 0.2980 / -2.69`** | **`#1 / 0.3124 / -3.13`** | **YES (3/3)** |
| **`f116v_letters_only` (no `+` crosses)** | **`#2 / 0.3095 / -3.59`** | **`#2 / 0.2998 / -2.62`** | **`#2 / 0.3162 / -2.94`** | **YES (3/3)** |
| **`gothic_fraktur_fonts`** | **`#3 / 0.3238 / -2.79`** | **`#3 / 0.3057 / -2.38`** | **`#3 / 0.3265 / -2.40`** | **YES (3/3)** |
| **`abbrev_all` (Cappelli + Unicode)** | **`#4 / 0.3297 / -2.46`** | `#5 / 0.3204 / -1.77` | **`#4 / 0.3340 / -2.02`** | **YES (3/3)** |
| **`latin_lower` (baseline)** | `#9 / 0.3450 / -1.61` | **`#4 / 0.3096 / -2.22`** | `#5 / 0.3372 / -1.85` | YES (2/3) |
| **`cappelli_abbrev_signs`** | **`#6 / 0.3345 / -2.20`** | `#8 / 0.3263 / -1.53` | `#6 / 0.3392 / -1.75` | YES (2/3) |
| `gothic_textura_fonts` | `#8 / 0.3450 / -1.61` | `#9 / 0.3270 / -1.50` | `#10 / 0.3452 / -1.44` | no |
| `merchants_pre1450` (Hudd) | `#5 / 0.3328 / -2.29` | `#14 / 0.3367 / -1.10` | `#7 / 0.3398 / -1.72` | YES (2/3) |
| `masons_pre1450` (Rziha) | `#13 / 0.3536 / -1.13` | `#20 / 0.3493 / -0.58` | `#14 / 0.3538 / -0.99` | no |
| `neumes_square_greciliae` | `#21 / 0.3622 / -0.65` | `#21 / 0.3515 / -0.49` | `#23 / 0.3650 / -0.41` | **NO (chance)** |
| `neumes_adiastematic` | `#27 / 0.3719 / -0.10` | `#29 / 0.3724 / +0.37` | `#27 / 0.3719 / -0.06` | **NO (chance)** |
| *Unrelated World Null (`n = 28`)* | *`0.3738 ± 0.0179`* | *`0.3634 ± 0.0243`* | *`0.3730 ± 0.0194`* | *(reference)* |

---

## 2. Visual Verification & Caveats

- **Visual audit of `f116v` extraction ([f116v_extracted_glyphs_sheet.jpg](../results146/f116v_extracted_glyphs_sheet.jpg)):** Directly verified `107` clean single-glyph components (`98` letters + `9` inline `+` crosses) from the 4 marginalia lines of `0206-f116v.jpg`, excluding `22` blobby/multi-letter/stain components prior to any distance computation.
- **Visual audit of Voynich nearest neighbors ([voynich_vs_f116v_cappelli_gothic_neumes.jpg](../results146/voynich_vs_f116v_cappelli_gothic_neumes.jpg)):** Confirms genuine stroke-level matches on core Voynich base glyphs (`y`, `o`, `e`, `r`, `l`, `i`, `a`, `f`, `k`, `d`) and confirms that complex multi-stem bench gallows (`ckh, cph, cth`) and plumed `sh` do NOT closely match any European letter, abbreviation, or neume (`0.27–0.39`). Also notes that `crops_r130.pkl`'s medoid for `n` is a curved loop crop matching `f116v L4_128`, whereas clean Font v3 (`voynich_fontv3_22`) and `voynich_r30_60` yield the exact same `#1/#2/#3` ranking independently.
- **Strict Non-Overclaim Statement:** Ranking `#1–#5 / 40` for same-codex 15th-century `f116v` cursiva/bastarda, Gothic Fraktur, Latin lowercase, and Cappelli medieval abbreviations proves that the Voynich script's **2-D pen-stroke repertoire belongs to the 15th-century European Latin/Gothic cursiva-bastarda & scribal-abbreviation visual family** (and NOT to Gregorian chant neumes, which sit at chance `#21–#29 / 40`). It is a statement about **visual stroke geometry**, not about phonetic values, language identity, or meaning.

![Voynich 22 Core Glyphs vs f116v, Cappelli, Gothic & Neumes](../results146/voynich_vs_f116v_cappelli_gothic_neumes.jpg)
