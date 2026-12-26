> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 152 — Wave-4 Proposal I: Real 1400s Medieval Scribal Shorthand / Cappelli Medical & Treatise Benchmark

- **Date:** 2026-11-24
- **Preregistration:** [PREREG152_PROPOSAL_I_MEDIEVAL_SHORTHAND.md](PREREG152_PROPOSAL_I_MEDIEVAL_SHORTHAND.md) (`PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx`, Wave-4 Proposal I)
- **Script:** [1521_proposal_i_medieval_shorthand.py](1521_proposal_i_medieval_shorthand.py)
- **Primary Source:** `CATMuS/medieval` (`66` authentic 14th–15th century Latin & Italian diplomatic manuscript transcriptions, `23,525` lines, preserving unexpanded MUFI/Cappelli scribal abbreviation marks, including medical treatises *Philadelphia College of Physicians 10a 135* [C14, `57.4%` abbreviated] and *Paris BIU Santé Médecine 5119* [C15, `43.1%` abbreviated])
- **Results & Figure:** `results152/eval_152.json`, `results152/proposal_i_medieval_shorthand_152.png`
- **Strict Scope:** Purely distributional, morphological, and information-theoretic measurements on authentic diplomatic medieval shorthand. Zero decipherment claims, zero assigned meanings.

---

## Executive Verdict: **`SHORTHAND_FALSIFIED_AS_DIRECT_VOYNICH_MODEL` (`0 / 4` Real Medieval Shorthand Corpora Pass Proposal I's Joint Gate; `1–2 / 6` Checks Only)**

Testing **genuine, heavily abbreviated 14th–15th century Latin treatises (`59.0%` abbreviated words), Latin documents of practice (`48.8%`), Latin medical treatises (`48.3%`), and diplomatic Italian manuscripts (`10.8%`)** across ALL FOUR certified dossier batteries (`R119 R107_v2`, `R144`, `R145`, `R148`) resolves the long-standing open caveat in `hypotheses/convergence.md` (*"real medieval scribal abbreviation remains untested"*):

**Real medieval scribal abbreviation moves in the EXACT OPPOSITE information-theoretic direction from Voynich.**
1. While authentic Cappelli/MUFI final signs and macrons *do* shorten words (`wl = 6.13 → 3.67–4.09`), lift first-order MI (`h1 - h2 = 0.59 → 0.90–1.15 bits`), and lift space-prediction `F1` (`0.245 → 0.551–0.566`, still far short of Voynich `0.854`),
2. **Removing natural-language redundancy pushes conditional entropy `h2` SHARPLY UPWARD (`3.47 → 4.00–4.48 bits`, `1.4–1.9 bits` AWAY from Voynich's `2.614`!)**, **explodes effective alphabet size (`n_sym99 = 41–95` vs Voynich `23`)**, **lowers inside-word role order (`U2+S3 OFC` drops from plain Latin `0.848` down to `0.752–0.803`, opposite Voynich `0.926–0.960`)**, **leaves 3-slot balance collapsed (`0.000–0.270` vs Voynich `0.930`)**, and leaves **`R107_v2 D = 7.42–7.71` (`1–4/14` constraints)** no closer to Voynich than unabbreviated Latin (`7.91`) or Italian (`7.51`).

---

## 1. Complete Multi-Battery Benchmark Table (`R119` + `R144` + `R145` + `R148`)

| Corpus | MSS (`abbr%`) | `n_sym99` | `wl` | `h1 − h2` | `h2` (`R107`) | Space `F1` | `R107_v2 D` (`C/14`) | `U1+S1 dH` | `U2+S3 OFC` | `slot_bal` (R144) | `K=25 dH2` (R148) | Gate (`/6`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`VOYNICH_TARGET`** | — | **23** | **4.21** | **1.678** | **2.614** | **0.854** | **0.00** (`0.98` FIT) | **0.047** | **0.926** *(0.951 char)* | **0.930** | **+0.065** | **6 / 6** |
| **`CATMUS_LAT_HEAVY_ATOMIC`** | 9 (`59.0%`) | **95** | 3.67 | 1.150 | **4.479** | 0.566 | **7.71** (`2/14`) | 0.035 | **0.752** | **0.000** | +0.065 | **2 / 6** |
| **`CATMUS_LAT_HEAVY_SEPMARK`** | 9 (`59.0%`) | **41** | 4.09 | 0.900 | **4.147** | 0.551 | **7.70** (`3/14`) | 0.035 | **0.783** | **0.000** | +0.065 | **1 / 6** |
| **`CATMUS_LAT_DOCS_ATOMIC`** | 9 (`48.8%`) | **67** | 4.50 | 1.036 | **4.004** | 0.393 | **7.43** (`1/14`) | 0.068 | **0.768** | 0.270 | +0.174 | **1 / 6** |
| **`CATMUS_ITA_DIPLOMATIC`** | 22 (`10.8%`) | **30** | 4.46 | 0.880 | **3.643** | 0.128 | **7.42** (`4/14`) | 0.050 | **0.865** | 0.158 | +0.057 | **1 / 6** |
| **`CATMUS_LAT_MEDICAL_ONLY`** | 2 (`48.3%`) | **72** | 4.68 | 1.007 | **3.689** *(unit)* | 0.352 | — *(n=3,473)* | — | **0.803** | — | — | Fails `h2, F1, OFC` |
| `CATMUS_LAT_STRIPPED_CTRL` | 9 (`0.0%`) | 19 | 3.97 | 0.523 | 3.683 | 0.001 | 7.44 (`5/14`) | −0.001 | 0.786 | 0.000 | −0.028 | Diacritic-strip ctrl |
| `NC_SHUFFLED_CATMUS` | 9 (`59.0%`) | 95 | 3.67 | 1.150 | 4.564 | 0.566 | 7.63 (`2/14`) | **−0.002** | 0.751 | 0.000 | **−0.026** | Shuffled neg ctrl |
| `CTRL_LAT_PLAIN` (`latin_bede`) | — | 19 | 6.13 | 0.592 | 3.472 | 0.245 | 7.91 (`2/14`) | 0.008 | 0.848 | 0.227 | +0.008 | Plain Latin |
| `CTRL_ITA_PLAIN` (`italian_dante`) | — | 20 | 3.95 | 0.907 | 3.377 | 0.191 | 7.51 (`2/14`) | 0.054 | 0.871 | 0.161 | +0.201 | Plain Italian |

*Blind control audit:*
- `NC_SHUFFLED_CATMUS` **PASSED** cleanly (`U1+S1 dH = -0.002`, `K=25 dH2 = -0.026`, `wo_res1 = 0.000`).
- On `PC_ABBR_SENSITIVITY` (`CATMUS_LAT_HEAVY` vs `CATMUS_LAT_STRIPPED_CTRL`), stripping all diacritics/MUFI signs dropped `n_sym99` from `95/41 → 19`, collapsed `F1` from `0.566 → 0.001`, dropped `h1 - h2` from `1.150 → 0.523`, and dropped `h2` from `4.479 → 3.683` — proving extreme instrument sensitivity to authentic scribal abbreviation marks. (Our narrow auxiliary length clause `sepmark_wl > stripped_wl + 0.30` showed `+0.12` [`4.09 vs 3.97`] only because stripping pure-symbol words like `⁊` and `ꝑ` removed 4,319 1-char tokens from the stripped denominator.)

---

## 2. Structural Takeaway & Closure of the Medieval Shorthand Hypothesis
1. **Why Cappelli shorthand cannot generate Voynich's `h2 = 2.61`:** Real 1400s medical and scholastic shorthand compresses predictable endings and syllables into specialized marks. By Shannon's source-coding theorem, compression *increases* per-symbol conditional entropy (`3.47 → 4.00–4.48 bits`) and alphabet cardinality (`19 → 41–95`), moving in the **opposite** direction from Voynich's ultra-low `h2 = 2.614` and compact `23`-sign inventory.
2. **Both atomic AND decomposed ("EVA-like") encodings fail identically:** Whether base+macron combinations are treated as single atomic signs (`ATOMIC`: `h2 = 4.479, n99 = 95, D = 7.71`) or split into base + trailing mark (`SEPMARK`: `h2 = 4.147, n99 = 41, D = 7.70`), authentic medieval scribal shorthand fails `h2`, `F1`, `U2+S3 OFC`, `slot_balance`, and `R107_v2 D`.
3. **Pure medical treatises confirm the exact same signature:** *Philadelphia College of Physicians 10a 135* (C14) + *Paris BIU Santé Médecine 5119* (C15) (`3,473` words, `48.3%` abbreviated) exhibit `n_sym99 = 72`, `h2_unit = 3.689`, `F1 = 0.352`, and `U2+S3 OFC = 0.803` — squarely inside the medieval shorthand cluster and far from Voynich.
