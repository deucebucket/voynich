> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 100 Addendum A: Thomas Eyre (1392) / Hudd #139 Named Pairs & By-Eye Contact Sheet Scoring

**Issue:** `#482` (Refs `#123`, `#181`, `#183`, `PR #254`)  
**Parent Round:** [`scripts100/REPORT100_DERIVED_SCRIPT.md`](REPORT100_DERIVED_SCRIPT.md)  
**Code:** [`scripts100/1063_eyre_sheets.py`](1063_eyre_sheets.py), [`scripts100/1064_eyre_hudd_pairs.py`](1064_eyre_hudd_pairs.py)  
**Machine-readable outputs:** [`results100/derived/eyre_hudd_pairs.json`](../results100/derived/eyre_hudd_pairs.json), [`results100/eyre_sheets/manifest.json`](../results100/eyre_sheets/manifest.json), [`results100/eyre_sheets/labels_pass1.json`](../results100/eyre_sheets/labels_pass1.json), [`results100/eyre_sheets/labels_pass2.json`](../results100/eyre_sheets/labels_pass2.json)  
**Scope:** Structural and geometric shape comparisons only. No decipherment claims, no meanings or translations assigned.

---

## 1. Executive Summary & Verdicts

During Round 100 (`#123`, `#181`, `#183`), contact-sheet generator [`scripts100/1063_eyre_sheets.py`](1063_eyre_sheets.py) and the blind 20% second-pass labels ([`results100/eyre_sheets/labels_pass2.json`](../results100/eyre_sheets/labels_pass2.json), `n = 98` marks across two blinded sheets) were prepared on the rescue branch (`origin/rescue/round100-eyre-2026-11-22`) to test the project owner's observation on the merchant mark of **Thomas Eyre of Bristol (Hudd #139, deed dated 14 March 1392)**:
1. Does the curled horizontal crossbar (`bar_curled`), the sign-of-four top (`four`), or the 2-shaped spiral base (`spiral2`) across the 488 Bristol merchant marks of Hudd (1911) show reproducible by-eye scoring (`Pass 1` vs blind `Pass 2`) and pre-1450 (`n = 241`) vs post-1450 (`n = 193`) dating structure?
2. Under Round 100's 112-rule derived-script modification grammar (`lib100d.py`), as well as the preserved Round-30/45 8-orientation shape metric (`results30/canon/pair_eyre139.json`) and Round-57B automatic curled-bar family test (`results57/curled_bar_ligch.json`), is Hudd #139 (either the whole mark or its curled crossbar) significantly closer to Voynich bench/gallows glyphs (`lig_ch`, `lig_sh`, `lig_ckh`, `lig_cth`, `s`) than complexity-matched null letters?

| Question / Sub-Test | Primary Quantitative Result | Verdict |
|---|---|---|
| **1. Blind 20% By-Eye Reliability (`n = 98` overlap of `488` Hudd marks)** | **`four`** (sign-of-four) is highly reproducible across passes (`3-way raw = 0.9694, kappa = 0.6872`; `yes/maybe vs no raw = 0.9796, kappa = 0.7892`; `strict yes kappa = 0.7401`). **`bar_curled`** (`raw = 0.8469`, `strict yes raw = 0.9082`, `kappa = 0.2735` due to Pass-1 tagging small hook-bars `bh` that Pass-2 calls straight at contact-sheet scale) and **`spiral2`** (`raw = 0.6224, kappa = 0.3184`; `yes/maybe kappa = 0.3667`) show only fair inter-pass kappa. | **`four` RELIABLE (`kappa = 0.69–0.79`); `bar_curled` (`kappa = 0.27`) and `spiral2` (`kappa = 0.32–0.37`) LOW-TO-FAIR.** |
| **2. Pre-1450 (`n = 241`) vs Post-1450 (`n = 193`) & 1392 Bristol Deed Cohort (`n = 12`)** | **`bar_curled`** is present at essentially equal rates before and after 1450 (`24/241 = 10.0%` vs `24/193 = 12.4%` strict `yes`, two-sided Fisher `p = 0.44364`; `34/241 = 14.1%` vs `30/193 = 15.5%` `yes/maybe`, `p = 0.68501`), including **`2/12` (`16.7%`)** in the 1392 Bristol deed cohort (`#139` Thomas Eyre and `#144` Edward Pounset). **`four`** rises mildly (`10/241 = 4.1%` vs `16/193 = 8.3%`, `p = 0.10190`; `1/12` in 1392: `#142`). **`spiral2`** increases significantly after 1450 (`10/241 = 4.1%` vs `33/193 = 17.1%` strict `yes`, `p = 0.00001`; `45.2%` vs `56.0%` `yes/maybe`, `p = 0.03345`). | **Curled crossbars (`10.0%` pre-1450, `2/12` in 1392) and sign-of-four (`4.1%` pre-1450, `1/12` in 1392) are genuinely attested before 1450; 2-shaped spiral bases expand post-1450 (`p = 1e-5`).** |
| **3. Round-100 112-Rule Derived-Script Grammar Tests on Hudd #139 (`7` named pairs)** | Across all 7 Hudd #139 source×target pairs (`hudd139_whole`, `hudd139_bar_hand`, `hudd139_bar_auto` against `lig_ckh, lig_cth, lig_ch, lig_sh, s`), **no pair beats complexity-decile-matched null letters** (`p_raw = 0.35484` to `0.89744`; **`p_holm_7 = 1.0` for all 7 pairs**). Best pair: `hudd139_bar_hand → lig_ch` (`mirTB|add_fork`, `D = 0.4708` vs null `0.5683 ± 0.2333`, `z = -0.418, p_raw = 0.35484`). | **`NULL / NOT SUPPORTED` (`7/7` pairs `p_holm_7 = 1.0`).** |
| **4. Synthesis with Round-30/45 (`pair_eyre139.json`) & Round-57B (`curled_bar_ligch.json`)** | Under Round-45's 8-orientation metric (positive control `rank 1/488`, `p = 0.0012`), whole `hudd.139` ranks `128/488` for `lig_ch` (`p = 0.9627`), `94/488` for `lig_cth` (`p = 0.0722`), and `71/488` for `lig_ckh` (`p = 0.0951`); with plate label removed, `eyre139_label_removed → lig_ckh` reaches raw `p = 0.0421` clean (`p = 0.0878` fast-hand) and `eyre139_curled_bar_part → lig_ch` reaches `p = 0.0975` clean (`0.0566` fast-hand), neither surviving Holm. In Round 57B, curled bars as a class (`n = 60`) sit closer to `lig_ch` than straight bars (`n = 171`, `p_holm = 0.0004`), **but negative-query specificity fails (`2/10` random non-Voynich letters pass `p < 0.01`) and Hudd #139's automatic bar ranks `50/60` among curled bars (`66.5%` of null letters closer).** | **`NOT SPECIFIC TO HUDD #139 OR VOYNICH lig_ch` (Hudd #139 ranks `50/60` among curled bars clean; class effect fails negative-query specificity).** |

---

## 2. By-Eye Contact Sheet Scoring & Pre-1450 vs Post-1450 Frequencies

### 2.1 Blind 20% Pass-2 Agreement (`n = 98` marks)
`scripts100/1063_eyre_sheets.py` rendered all 488 Hudd merchant marks in a seeded random order (`seed = 10001`, 6 sheets of 84 cells without dates or owner names) and drew a 20% blind subsample (`n = 98` marks, `seed = 10002`, 2 sheets) scored independently in `results100/eyre_sheets/labels_pass2.json`:

| Feature | Pass 1 Counts (`n = 98` blind subset) | Pass 2 Counts (`n = 98` blind subset) | 3-Way Raw Agreement | 3-Way Cohen's `kappa` | Strict `yes` Raw Agreement | Strict `yes` `kappa` | `yes/maybe` Raw Agreement | `yes/maybe` `kappa` |
|---|---|---|---|---:|---:|---:|---:|---:|
| **`bar_curled`** (hooked/curled crossbar) | `yes: 10, maybe: 2, no: 86` | `yes: 3, maybe: 4, no: 91` | `0.8469` | `0.1552` | **`0.9082`** | `0.2735` | `0.8469` | `0.1322` |
| **`four`** (sign-of-four) | `yes: 5, maybe: 0, no: 93` | `yes: 3, maybe: 2, no: 93` | **`0.9694`** | **`0.6872`** | **`0.9796`** | **`0.7401`** | **`0.9796`** | **`0.7892`** |
| **`spiral2`** (2-shaped base / loop) | `yes: 10, maybe: 42, no: 46` | `yes: 4, maybe: 20, no: 74` | `0.6224` | `0.3184` | **`0.8980`** | `0.2415` | `0.6735` | `0.3667` |

### 2.2 Period Breakdown (`pre1450` vs `later_ge_1450` vs `undated` vs `cohort_1392`)

| Period / Cohort | Marks (`N`) | `bar_curled` Strict `yes` (`yes+maybe`) | `four` Strict `yes` (`yes+maybe`) | `spiral2` Strict `yes` (`yes+maybe`) |
|---|---:|---|---|---|
| **Pre-1450 (`year < 1450`)** | `241` | **`24` (`10.0%`)** / `34` (`14.1%`) | **`10` (`4.1%`)** / `13` (`5.4%`) | **`10` (`4.1%`)** / `109` (`45.2%`) |
| **Later (`year >= 1450`)** | `193` | **`24` (`12.4%`)** / `30` (`15.5%`) | **`16` (`8.3%`)** / `19` (`9.8%`) | **`33` (`17.1%`)** / `108` (`56.0%`) |
| **Two-Sided Fisher `p` (`pre1450` vs `later`)** | `434` | `p = 0.44364` (`p = 0.68501`) | `p = 0.10190` (`p = 0.09606`) | **`p = 0.00001`** (`p = 0.03345`) |
| **1392 Bristol Deed Cohort (`year == 1392`)** | `12` | **`2` (`16.7%`)**: `#139` Thomas Eyre, `#144` Edward Pounset | **`1` (`8.3%`)**: `#142` | **`0` (`0.0%`)** / `7` (`58.3%` `maybe`) |
| **Undated (`year is None`)** | `54` | `0` (`0.0%`) | `0` (`0.0%`) | `0` (`0.0%`) |
| **All Hudd Marks (`all_488`)** | `488` | **`48` (`9.8%`)** / `64` (`13.1%`) | **`26` (`5.3%`)** / `32` (`6.6%`) | **`43` (`8.8%`)** / `217` (`44.5%`) |

### 2.3 Audit of the 12 Marks in the 1392 Bristol Deed Cohort
Hudd (1911) records 12 merchant marks dated to **1392** (Bristol deeds and seals):
- **Hudd #139 (Thomas Eyre, deed dated 14 March 1392):** Part tokens `ct:TC` (top cross), `ox:UC` (upper saltire/circle), `bh:MC` (mid-staff hooked/curled horizontal crossbar), `lp:FC` (foot loop). Scored `bar_curled = yes`, `four = no`, `spiral2 = maybe`.
- **Hudd #144 (Edward Pounset, 1392):** Part tokens `ct:TC, bc:FC, xf:FL, xf:FR`. Scored `bar_curled = yes`, `four = no`, `spiral2 = no`.
- **Hudd #142 (1392):** Part tokens `four:TC, bs:UC, init:-, P_jupiter:-`. Scored `bar_curled = no`, `four = yes`, `spiral2 = no`.
- **Remaining 9 marks dated 1392 (`#126` Henry Plom, `#128`, `#130` Richard Spicer, `#135` John atte Haye, `#137` John Inhyne, `#138` Ionannis Prentys, `#140` William Bekeswell, `#143`, `#455`):** All `bar_curled = no, four = no` (with `#128`, `#130`, `#455` also falling in the blind Pass-2 sample and agreeing `100%` on `bar_curled = no, four = no`).

---

## 3. Round-100 112-Rule Derived-Script Grammar Tests on Hudd #139

We tested three masks extracted from Hudd #139 (`hudd139_whole` with the small plate-number label `<8%` area removed; `hudd139_bar_hand`, the PR #254 hand-cropped curled crossbar `rows 148..222, cols 120..385`; and `hudd139_bar_auto`, Round 57B's morphological horizontal-bar crop `bh:MC`, `IoU = 0.7128` with the hand crop) across all **112 typed geometric + stroke-edit rules** of `scripts100/lib100d.py`, benchmarked against complexity-decile-matched null letters from 36 comparison scripts:

| Pair ID | Source Mask | Voynich Target | `identity` `D` | `rot180` `D` | `mirTB` `D` | Best 112-Rule Transform | Best `D` | Decile Null Mean ± SD (`n`) | `z`-score | Raw `p_raw` | 7-Test `p_holm_7` | Rank Among 80 Sampled Hudd Marks |
|---|---|---|---:|---:|---:|---|---:|---|---:|---:|---:|---:|
| **`hudd139_bar_hand__lig_ch`** | Hand-cropped curled bar | `lig_ch` | `0.7235` | `0.7224` | `0.5925` | `mirTB\|add_fork` | **`0.4708`** | `0.5683 ± 0.2333` (`123`, dec 1) | `-0.418` | `0.35484` | **`1.00000`** | `3 / 80` |
| **`hudd139_whole__lig_ckh`** | Whole mark (clean) | `lig_ckh` | `0.8532` | `0.8702` | `0.8732` | `transpose\|none` | **`0.6461`** | `0.6825 ± 0.1581` (`116`, dec 9) | `-0.230` | `0.43590` | **`1.00000`** | `10 / 80` |
| **`hudd139_whole__s`** | Whole mark (clean) | `s` | `1.1449` | `1.1701` | `1.1268` | `rot270\|drop_long` | **`0.9153`** | `0.9002 ± 0.2061` (`116`, dec 9) | `+0.073` | `0.56410` | **`1.00000`** | `13 / 80` |
| **`hudd139_bar_auto__lig_ch`** | Auto curled bar (`bh:MC`) | `lig_ch` | `0.7658` | `0.7075` | `0.7189` | `mirLR\|add_tail` | **`0.5343`** | `0.5337 ± 0.1899` (`121`, dec 0) | `+0.003` | `0.59016` | **`1.00000`** | `3 / 80` |
| **`hudd139_whole__lig_ch`** | Whole mark (clean) | `lig_ch` | `1.3824` | `1.4225` | `1.3485` | `antitranspose\|add_fork` | **`0.9804`** | `0.8894 ± 0.1838` (`116`, dec 9) | `+0.495` | `0.73504` | **`1.00000`** | `16 / 80` |
| **`hudd139_bar_auto__lig_sh`** | Auto curled bar (`bh:MC`) | `lig_sh` | `1.4626` | `1.3523` | `1.4730` | `rot90\|add_tail` | **`1.0153`** | `0.8493 ± 0.2088` (`121`, dec 0) | `+0.795` | `0.84426` | **`1.00000`** | `50 / 80` |
| **`hudd139_whole__lig_cth`** | Whole mark (clean) | `lig_cth` | `1.0259` | `0.9988` | `0.9860` | `transpose\|add_cross` | **`0.7141`** | `0.5707 ± 0.1273` (`116`, dec 9) | `+1.127` | `0.89744` | **`1.00000`** | `18 / 80` |

---

## 4. Synthesis with Round-30/45 (`pair_eyre139.json`) & Round-57B (`curled_bar_ligch.json`)

To ensure complete ledger continuity across all three shape instruments applied to Hudd #139:
1. **Round-30 / Round-45 8-Orientation Shape+Structure Metric (`results30/canon/pair_eyre139.json`, `488` Hudd marks vs `830` null letters from `37` scripts):**
   - **Positive control (`warped_rot90_query`):** Recovers `hudd.93` at `rank 1/488` (`D = 0.2224` clean / `0.1783` fast-hand, `p_pair = 0.00120`) and `hudd.139` at `rank 3/488` clean (`D = 0.2834`, `p_pair = 0.00120`) and `rank 1/488` fast-hand (`D = 0.1721`, `p_pair = 0.00120`).
   - **Whole mark as indexed (`hudd.139`):** Not close to `lig_ch` (`D = 1.6372, rank 128/488, p = 0.9627` clean; `D = 1.4342, rank 168/488, p = 0.9531` fast-hand), `lig_cth` (`D = 0.9500, rank 94/488, p = 0.0722` clean; `D = 1.0154, rank 198/488, p = 0.5475` fast-hand), or `lig_ckh` (`D = 0.9957, rank 71/488, p = 0.0951` clean; `D = 0.9507, rank 104/488, p = 0.4477` fast-hand).
   - **Plate-number label removed (`eyre139_label_removed`):** Nearest target is `lig_ckh` (`D = 0.5262, rank 6/489, raw p_pair = 0.0421` clean; `D = 0.5112, rank 6/489, p_pair = 0.0878` fast-hand), which does not survive multiple-pair correction across the 9-pair matrix (`p_holm >= 0.379`).
   - **Hand-cropped curled bar (`eyre139_curled_bar_part`):** Against `lig_ch`, reaches `D = 0.7763` (`rank 5/489`, `p_pair = 0.0975` clean) and `D = 0.6366` (`rank 4/489`, `p_pair = 0.0566` fast-hand) — marginal raw leads that do not pass `p < 0.05`.
2. **Round-57B Automatic Curled-Crossbar Family Test (`results57/curled_bar_ligch.json`, `60` curled bars `[27 bh + 33 bc]` vs `171` straight bars `[bs]`):**
   - As a class, curled crossbars are closer to `lig_ch` than straight crossbars (`clean_a` median `0.7074 vs 0.8938`, `diff = -0.1864`, `z = -4.929`, `p_holm = 0.0004`; `clean_b` vs 830 null letters `0.3974 vs 0.5055`, `z = -2.897`, `p_holm = 0.0048`).
   - **Why that class effect does not certify Hudd #139 ↔ `lig_ch`:**
     1. **Negative-query specificity fails:** Any simple horizontal stroke with curled/hooked ends matches generic C-shaped/arch letters across unrelated scripts (`2/10` random non-Voynich letter queries in Round 57B reach `p < 0.01`, e.g., Syriac/Gurmukhi/Ethiopic).
     2. **Hudd #139's own automatic bar is ordinary within the curled-bar class:** Under the automatic bar crop (`IoU = 0.7128` with the hand crop), Hudd #139 ranks **`50 / 60`** among curled bars (`180 / 231` among all bars, `D = 1.0537`, with **`66.51%`** of null letters closer) on the clean metric and **`14 / 60`** (`27 / 231`, `D = 0.5181`, `8.07%` of null letters closer) on the fast-hand metric.
