> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 142 (Round 25b): Mute One Symbol at a Time — Intrinsic Word-Structure Linker / Punctuation / Filler Test (`#161`)

- **Issue**: `source issue #161` (Repairs Round 25 / `PR #192`, where the external "distance to nearest language" statistic failed its planted-linker positive control in 21/45 cells — notably English 3/15 — leaving scoreboard item `symbol-muting-hidden-linker` blind)
- **Date**: 2026-11-24
- **Scope**: Purely intrinsic lexical, morphological, and distributional measurements. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All `9 / 9` positive-control cells (`3` languages: `latin_bede`, `italian_dante`, `english` × `3` planting modes: `join` hidden word-splitter, `mid` hidden mid-word filler, `edge` hidden edge marker, at `5%` planting rate) AND `3 / 3` negative-control unplanted clean languages (`0` false `#1` extreme outliers) (`scripts142/1421_controls_pilot.py`) are executed and verified (`all_controls_pass == True`) BEFORE running on real Voynich (`scripts142/1422_run_voynich.py`).

---

## 1. Three Intrinsic Word-Structure Muting Modes (Evaluated Per Glyph Unit `g`)

All tests run on **atomic Voynich glyph units** (preserving all 4 bench gallows `cth, ckh, cph, cfh`, `ch`, `sh`, `qo`, and all ordinary single glyphs with `>= 50` qualifying occurrences; sensitivity check also run on raw 1-char EVA).

### Mode 1 (`M_SPLIT` — Hidden Word-Separator / Linker Joining `A + g + B`)
- For every word `w` containing unit `g` strictly in its interior (`0 < i < len(w) - 1`), split `w` at `g` into `(left, right)`.
- Measure:
  - `both_attest(g)`: fraction of interior tokens where **BOTH** `left` and `right` independently occur (`freq >= 3`) as standalone words in the corpus (excluding words containing `g`).
  - `excess_split(g) = both_attest(g) - rand_split_attest(g)`, where `rand_split_attest(g)` splits the **exact same words** at a random interior index `j != i` (`20` draws per token), controlling completely for word length!
  - **Planted linker signature**: `excess_split(g) >= +0.30` AND `both_attest(g) >= 0.35` (calibrated for inflected-language hapax rates where `P(both freq>=3) ~ 0.43` in Latin) AND rank `#1` across the alphabet.

### Mode 2 (`M_DEL_MID` — Meaningless Mid-Word Filler / Silent Hyphen `pref + g + suf`)
- For every word `w` containing unit `g` strictly in its interior, delete `g` to obtain `w_del = pref + suf`.
- Measure:
  - `del_attest(g)`: fraction of interior tokens where `w_del` independently occurs (`freq >= 3`) as a standalone word in the corpus.
  - `excess_del_mid(g) = del_attest(g) - rand_del_attest(g)` (deleting a random interior index `j != i` from the exact same words).
  - **Planted mid-word filler signature**: `excess_del_mid(g) >= +0.30` AND `del_attest(g) >= 0.35`.

### Mode 3 (`M_STRIP_EDGE` — Meaningless Word-Initial or Word-Final Marker `g+stem` or `stem+g`)
- Separately for **word-initial `g`** (`>= 50` tokens) and **word-final `g`** (`>= 50` tokens):
  - Strip edge `g` to obtain `stem` (`len >= 1` unit) and measure:
    1. `edge_attest(g)`: fraction of tokens where `stem` occurs (`freq >= 3`) as an independent standalone word.
    2. `excess_edge(g) = edge_attest(g) - rand_edge_attest(g)` (vs stripping the opposite edge or random-glyph baseline).
    3. `ppmi_sub(g)`: mean PPMI `(left_word, right_word)` context cosine between `(w, stem)` across attested minimal pairs (`freq(w) >= 10, freq(stem) >= 10`), distinguishing a true **meaningless / optional edge marker** (`ppmi_sub >> random pair baseline` AND `edge_attest >= 0.60`) from ordinary prefix/suffix morphology or accidental letter collisions!

---

## 2. Blind Controls & Gates (Piloted Across Latin, Italian & English Before Voynich)

| Control | Setup | Gate |
|---|---|---|
| **`PC-JOIN-3LANG`** | Plant hidden word-joiner `#` fusing `5%` of consecutive word pairs in `latin_bede`, `italian_dante`, AND `english` (`UD-EWT`, 34,873 words) | `#` ranks **`#1`** with `both_attest >= 0.50` and `excess_split >= +0.30` in **all `3 / 3` languages** (`100%`) |
| **`PC-MID-3LANG`** | Plant meaningless mid-word filler `#` into `5%` of words (`len >= 3`) in all `3` languages | `#` ranks **`#1`** with `del_attest >= 0.50` and `excess_del_mid >= +0.30` in **all `3 / 3` languages** (`100%`) |
| **`PC-EDGE-3LANG`** | Plant meaningless edge marker `#` onto `5%` of word starts (and separately word ends) in all `3` languages | `#` ranks **`#1`** with `edge_attest >= 0.60` and `ppmi_sub > 2×` random-pair null in **all `3 / 3` languages** (`100%`) |
| **`NC-CLEAN-3LANG`** | Unplanted clean `latin_bede`, `italian_dante`, and `english` | **`0 / 3`** natural letters pass the `PC-JOIN` or `PC-MID` hidden-linker gate (`excess >= +0.30 & attest >= 0.50`) |
