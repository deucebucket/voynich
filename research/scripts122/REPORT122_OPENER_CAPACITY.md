# Round 122 — Paragraph-Opener Gallows Capacity & Held-Out Link Test (`#375`)

- **Date:** 2026-11-24
- **Preregistration:** `scripts122/PREREG122_OPENER_CAPACITY.md` (executing Review 3 Proposal 6, Issue `#375`; complements Round 93 without any fixed digit mapping)
- **Code & Data:** `scripts122/1221_controls_pilot.py` → `results122/controls_pilot122.json`; `scripts122/1222_run_voynich.py` → `results122/opener_capacity122.json`
- **Strict scope:** Purely information-theoretic and statistical measurements on the Round-93 reliable opener catalogue (`results93/catalogue.json`, `results93/kappa.json`, `n = 711` readable labelled paragraphs) and Round-59 blind plant counts (`results59/counts.json`). Zero digit mappings, zero decipherment claims, zero assigned meanings.

---

## 1. Headline Verdict

**Controls Certified (`5/5 PASS`); "A Number or a Count" FALSIFIED Without Any Digit Mapping — Paragraph Openers Form a Small Structural Sign Inventory (`~2.2–3.3` Raw Bits; `1.16` Extra Bits Beyond Gallows Class `F`) With Zero Held-Out Count Link.**

1. **Controls Certified (`all_gates_pass = true`, 30 seeds each, run prior to Voynich):**
   - **Positive Control P1 (achievable Round-93 codebook + measured `kappa.json` noise):** **`100%` power (`30/30`, `p < 0.01`)** on both `n_words` (`mean EVAL rho = 0.9354`, `H_cat = 6.535 bits`, `H_ext = 8.191 bits`) and `n_lines` (`mean EVAL rho = 0.9389`, `H_cat = 6.381 bits`, `H_ext = 8.058 bits`).
   - **Negative Control N1 (fixed 6-sign random alphabet):** `max H = 2.5845 < 3.0 bits`, `FPR = 0.033` (`n_words`) / `0.067` (`n_lines`).
   - **Negative Control N2 (within-section shuffled Voynich labels):** `FPR = 0.000` (`n_words`) / `0.100` (`n_lines`).
2. **Part 1 — Information Capacity Falls Strictly Below the 5.0-Bit Count Threshold (Even Before Subtracting Rater Noise):**
   - **Gallows form `F` alone:** `H_emp = 2.1785 bits` (`H_MM = 2.1856`, 95% bifolium-bootstrap CI `[2.055, 2.300]`, effective alphabet `4.53`).
   - **Core reliable discrete vector `L_cat` (7 slots passing `kappa.json` gate: `F, LG, LP, R, RE, RG, QTR`):** **`H_emp = 3.3340 bits`** (`H_MM = 3.3807`, CI `[3.152, 3.480]`, effective alphabet `10.08`). **Just 5 single shapes account for `82.8%` of all `711` openers:** plain `t` (`21.5%`), plain `p` (`19.0%`), extended-reach `p` (`19.0%`), `not_gallows` (`12.0%`), and plain `k` (`11.4%`).
   - **Conditional on `F` (`L_cat | F`):** ONLY **`1.1556 bits`** (`H_MM = 1.1951`, effective alphabet `2.23`) — essentially **one single binary bit** (whether `p` carries an extended reach bar `R=True` vs `R=False`).
   - **Extended reliable vector `L_ext` (9 slots adding integer `RS_w, RS_g`):** `H_emp = 4.0470 bits` (`H_MM = 4.1343`, CI `[3.690, 4.243]`, `L_ext | F = 1.8685 bits`); even adding 4-quantile continuous `RL` reaches only `4.3006 bits` (`H_MM = 4.4092`, CI `[3.841, 4.537]`) — **still strictly `< 5.0` bits** and well below the bits required for `n_words` (`6.250 bits`), `folio_num` (`6.113 bits`), `order` (`9.474 bits`), or `plant_leaves` (`4.753 bits`).
3. **Part 2 — Held-Out Model-Free Rank Links (`FIT = 359 → EVAL = 352`, 10 Properties, Zero Digit Mapping):**
   - **Zero-parameter visual complexity:** `0/10` properties pass (`min p_holm = 0.7419`; `n_words +0.092`, `n_lines +0.055`, `order +0.066`, `par_on_page +0.003`, `plant_* -0.048..+0.030`).
   - **Model-free ridge over all reliable slots (`L_cat` & `L_ext`):** `n_words` (`+0.027, p_holm = 1.0`), `n_lines` (`+0.015, p_holm = 1.0`), `first_line_words` (`+0.074, p_holm = 1.0`), and all 4 Round-59 plant counts (`+0.005..+0.110, all p_holm = 1.0`) are **100% NULL** (and reversed `EVAL → FIT` is identical).
   - **Two pooled effects decompose cleanly into section/scribe shift and page-top layout (NOT a counter):**
     - `order` / `folio_num` (`+0.183 / +0.184`, `p_holm = 0.009`; within `F=p`: `+0.305 / +0.316`, `p_holm = 0.003`): driven entirely by extended-reach `p` (`R=True`) rising from **`27.2%`** in early Herbal (`n=92`) to **`76.6%`** in Biological (`n=47`) and **`60.6%`** in late Stars (`n=142`); **completely NULL within Herbal (`p_holm = 1.0`, `rho = -0.05`) and within Stars (`p_holm = 1.0`)**.
     - `par_on_page` (`+0.221`, `p_holm = 0.002`): driven by the binary page-top vs. lower-paragraph contrast (`par_on_page == 0`: `not_gallows 7.4%, R=True 19.3%` vs `par_on_page > 0`: `not_gallows 13.8%, R=True 31.4%`); **completely NULL inside Stars (`n=291`, `p_holm = 1.0`)** where pages carry up to 17 sequential paragraphs.
     - Inside `t`, `k`, and `f`, `0/6` properties pass (`min p_holm = 0.276–1.000`). Inside Biological (`n=43` EVAL), `n_words` shows a sign-flip artifact (`EVAL rho = -0.578`, opposite to training sign because `not_gallows` had `n=4` long paragraphs in FIT vs `n=12` short paragraphs in EVAL).

---

## 2. Part 1 — Opener Capacity vs. Candidate Property Bit Requirements

| Representation / Property | `n` | Observed Types `K` | `H_emp` (bits) | `H_MM` (bits) | 95% Bifolium Boot CI | Eff. Alphabet $2^H$ |
|---|---:|---:|---:|---:|---|---:|
| `F` alone (gallows class) | 711 | 8 | 2.1785 | 2.1856 | `[2.055, 2.300]` | 4.53 |
| **`L_cat` (7 reliable discrete slots)** | **711** | **47** | **3.3340** | **3.3807** | **`[3.152, 3.480]`** | **10.08** |
| **`L_cat \| F` (extra bits given `F`)** | **711** | — | **1.1556** | **1.1951** | — | **2.23** |
| `L_ext` (9 reliable slots, incl. `RS_w, RS_g`) | 711 | 87 | 4.0470 | 4.1343 | `[3.690, 4.243]` | 16.53 |
| `L_ext \| F` (extra bits given `F`) | 711 | — | 1.8685 | 1.9487 | — | 3.65 |
| `L_ext + RL_4bin` (upper bound) | 711 | 108 | 4.3006 | 4.4092 | `[3.841, 4.537]` | 19.71 |
| *Target:* `n_words` | 711 | 122 | 6.250 | 6.373 | — | 76.1 |
| *Target:* `n_lines` | 711 | 28 | 3.344 | 3.371 | — | 10.2 |
| *Target:* `first_line_words` | 711 | 19 | 3.186 | 3.204 | — | 9.1 |
| *Target:* `order` (running index) | 711 | 711 | 9.474 | — | — | 711.0 |
| *Target:* `par_on_page` | 711 | 18 | 3.217 | 3.234 | — | 9.3 |
| *Target:* `folio_num` | 711 | 99 | 6.113 | 6.212 | — | 69.2 |
| *Target:* `plant_leaves` / `flowers` / `roots` / `stems` | 229 | 37 / 22 / 17 / 9 | 4.753 / 3.647 / 3.676 / 1.843 | — | — | — |

---

## 3. Part 2 — Held-Out Model-Free Rank Associations (`FIT 359 → EVAL 352`, 5,000 Perms)

| Property | Complexity `ρ` (`p_holm`) | Ridge `L_cat` `ρ` (`p_holm`) | Ridge `L_ext` `ρ` (`p_holm`) | Reversed `EVAL→FIT` `ρ` | Extra Slots Only (no `F`) `ρ` (`p_holm`) |
|---|---:|---:|---:|---:|---:|
| `n_words` | `+0.092` (0.742) | `-0.027` (1.000) | `+0.027` (1.000) | `-0.007` | `+0.016` (1.000) |
| `n_lines` | `+0.055` (1.000) | `+0.024` (1.000) | `+0.015` (1.000) | `+0.001` | `+0.018` (1.000) |
| `first_line_words` | `+0.050` (1.000) | `+0.075` (1.000) | `+0.074` (1.000) | `+0.138` | `+0.103` (0.143) |
| `order` *(section confound)* | `+0.066` (1.000) | `+0.141` (0.065) | `+0.183` (0.009) | `+0.169` | `+0.193` (0.004) |
| `par_on_page` *(page-top layout)* | `+0.003` (1.000) | `+0.211` (0.002) | `+0.221` (0.002) | `+0.243` | `+0.214` (0.002) |
| `folio_num` *(section confound)* | `+0.066` (1.000) | `+0.140` (0.065) | `+0.184` (0.009) | `+0.167` | `+0.187` (0.002) |
| `plant_leaves` | `-0.048` (1.000) | `+0.011` (1.000) | `+0.005` (1.000) | `-0.011` | — |
| `plant_flowers` | `-0.004` (1.000) | `+0.062` (1.000) | `+0.091` (1.000) | `-0.046` | — |
| `plant_roots` | `+0.030` (1.000) | `+0.107` (1.000) | `+0.110` (1.000) | `+0.144` | — |
| `plant_stems` | `+0.001` (1.000) | `+0.058` (1.000) | `+0.059` (1.000) | `+0.043` | — |

---

## 4. Caveats
- The 9 Round-93 label slots that failed `kappa.json` reliability (`LE, AT, BR, BW, PL, H8, QTL, QBR, QBL`) were excluded per preregistration because inter-rater noise on unreliable slots cannot carry reproducible information.
- A non-monotonic hash or external-key index unrelated to any measured manuscript property (`n_words`, `n_lines`, `order`, `folio_num`, `par_on_page`, `plant_*`) is bounded strictly by the measured capacity (`<= 3.38` raw bits on `L_cat`; `1.16` bits beyond `F`), which can distinguish at most ~10 equiprobable states — far below years, word counts, or multi-digit numbers.
