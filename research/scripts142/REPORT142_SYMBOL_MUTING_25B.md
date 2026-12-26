> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Report 142 (Round 25b): Mute One Symbol at a Time — Intrinsic Word-Structure Linker / Punctuation / Filler Test (`#161`)

- **Issue**: `source issue #161` (Repairs Round 25 / `PR #192`, whose external nearest-language-distance statistic failed 21/45 planted-control cells — notably English 3/15 — leaving scoreboard item `symbol-muting-hidden-linker` blind)
- **Preregistration**: [`PREREG142_SYMBOL_MUTING_25B.md`](PREREG142_SYMBOL_MUTING_25B.md)
- **Scripts**: [`common142.py`](common142.py), [`1421_controls_pilot.py`](1421_controls_pilot.py), [`1422_run_voynich.py`](1422_run_voynich.py)
- **Results**: [`results142/controls_pilot142.json`](../results142/controls_pilot142.json), [`results142/symbol_muting142.json`](../results142/symbol_muting142.json)
- **Scope**: Purely intrinsic lexical, morphological, and distributional measurements. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict: `NO_SINGLE_HIDDEN_LINKER_OR_PUNCTUATION (SLOT-GRAMMAR HINGE EXPLAINS 1-UNIT SPLITS)`

All **`12 / 12`** blind control cells across **English (`UD-EWT`), Italian (`dante`), and Latin (`bede`)** passed **`100%`** BEFORE evaluating Voynich (`PC-JOIN-3LANG`: planted `#` ranks `#1` with `both_attest = 0.433–0.646` and `ge2u = 0.426–0.595`; `PC-MID-3LANG`: `#` ranks `#1` at `0.571–0.750`; `PC-EDGE-3LANG`: `#` ranks `#1` at `5.78×–6.92×` random PPMI on both initial and final edges; `NC-CLEAN-3LANG`: `0 / 3` false positives across all 78 natural letters).

Evaluating every Voynich glyph unit (`35,070` running words, both atomic units preserving `cph/cfh/cth/ckh/ch/sh/qo` and raw 1-char EVA sensitivity) yields a **two-part certified conclusion**:

1. **No single hidden word-joining punctuation/hyphen, silent mid-word filler, or silent edge marker exists (`FALSIFIED`)**:
   - **Mode 1 (`M_SPLIT` on real multi-unit halves `len(L) >= 2 & len(R) >= 2`)**: **`0` Voynich glyphs** pass the hidden word-joiner gate (`hits_ge2u = []`, max `0.1826` on atomic units / `0.3322` on raw 1-char EVA), whereas a true `5%`-rate hidden word-joiner `#` achieves **`0.5945` in English, `0.4636` in Italian, and `0.4262` in Latin**.
   - **Mode 2 (`M_DEL_MID` — meaningless mid-word filler)**: No high-frequency silent filler exists. Only rare `s` (`n = 259`, `del_att = 0.371`, excess `+0.324`) and apostrophe/plume `'` (`n = 80`, `0.375`, `+0.275`) sit near the `0.35` floor — far below a planted filler (`0.57–0.75` excess in Latin/Italian/English). On raw 1-char EVA, `e` (`0.716`) and `i` (`0.729`) reflect ordinary run-shortening (`ee -> e`, `ii -> i`), not a silent hyphen.
   - **Mode 3 (`M_STRIP_EDGE` — meaningless initial/final marker)**: No glyph approaches the **`5.78×–6.92×`** random-PPMI substitutability of a planted optional edge marker. Highest Voynich edge ratios are initial `s` (`2.11×`, `9` pairs) and final `l` (`2.22×`, `16` pairs) — reflecting known morphological/line-start alternations (C3a/C3b), not silent edge punctuation.

2. **Distinctive Voynich Slot-Grammar Hinge Signature (`both >= 1u` splits)**:
   - Unlike all `78` letters of Latin, Italian, and English (`0` letters clear `+0.30` excess), **`10` different Voynich units** — led by **all four gallows `p (0.791)`, `f (0.748)`, `t (0.710)`, `k (0.690)` plus `l (0.611)` and `r (0.456)`** — hit **`+0.43 to +0.76` excess** when 1-unit prefixes are allowed (`both_attest >= 1u`), then **collapse to `0.049–0.183` when requiring `len(L) >= 2 & len(R) >= 2`**.
   - Direct inspection of the split halves reveals why: `70%+` of those splits separate Voynich's tiny 1-unit standalone prefix slot **`{o, qo, y}`** (`p`: `o 267, qo 149, y 58`; `k`: `qo 2281, o 1472, y 348`; `t`: `o 1351, qo 850, y 340`) from standalone core/suffix words **`{chedy, aiin, eey, eedy, ar, al, y}`**. Rather than a single hidden punctuation symbol, this is a crisp intrinsic signature of Voynich's **rigid `[prefix] + [gallows/hinge] + [core/suffix]` slot grammar**.

---

## 1. Blind Controls Pilot Across Latin, Italian & English (`12 / 12` PASS)

| Language (`N = 34,873`) | `PC-JOIN` (`#` `both_att` / `+excess` / `ge2u`, rank) | `PC-MID` (`#` `del_att` / `+excess`, rank) | `PC-EDGE` (`#` init & fin `att` / `PPMI ratio`, rank) | `NC-CLEAN` (False Linkers) |
|---|---|---|---|---|
| **English (`UD-EWT`)** | `0.6458` (`+0.6458`, **`ge2u = 0.5945`**) `#1` **PASS** | `0.7504` (`+0.7496`) `#1` **PASS** | `0.793 / 6.81×` & `0.786 / 6.80×` `#1` **PASS** | `0` **PASS** |
| **Italian (`dante`)** | `0.6147` (`+0.6110`, **`ge2u = 0.4636`**) `#1` **PASS** | `0.6968` (`+0.6933`) `#1` **PASS** | `0.747 / 6.21×` & `0.750 / 5.78×` `#1` **PASS** | `0` **PASS** |
| **Latin (`bede`)** | `0.4330` (`+0.4330`, **`ge2u = 0.4262`**) `#1` **PASS** | `0.5709` (`+0.5657`) `#1` **PASS** | `0.668 / 6.92×` & `0.659 / 6.53×` `#1` **PASS** | `0` **PASS** |

---

## 2. Real Voynich Results (`35,070` Running Words, Atomic Units)

### Mode 1 (`M_SPLIT`): Top-6 Interior Split Units (`hits_ge2u = []`)

| Unit | `n` Interior | `both >= 1u` (`+excess`) | `both >= 2u` (`+excess`) | Top Left Halves | Top Right Halves |
|---|---:|---:|---:|---|---|
| `p` | 746 | `0.7909` (`+0.7641`) | **`0.0845`** (`+0.0845`) | `o (267), qo (149), y (58)` | `chedy (106), chey (54), chy (50)` |
| `f` | 230 | `0.7478` (`+0.7261`) | **`0.1826`** (`+0.1826`) | `o (54), qo (36), y (16)` | `chedy (24), chdy (17), chy (14)` |
| `t` | 4,144 | `0.7104` (`+0.6525`) | **`0.0492`** (`+0.0492`) | `o (1351), qo (850), y (340)` | `y (315), aiin (281), ar (237)` |
| `k` | 7,937 | `0.6897` (`+0.6497`) | **`0.0868`** (`+0.0868`) | `qo (2281), o (1472), y (348)` | `aiin (680), eey (667), eedy (564)` |
| `l` | 2,827 | `0.6112` (`+0.5773`) | **`0.1670`** (`+0.1670`) | `o (808), a (162), da (127)` | `y (187), dy (130), chedy (74)` |
| `r` | 1,028 | `0.4562` (`+0.4300`) | **`0.1498`** (`+0.1498`) | `o (132), a (93), da (51)` | `y (99), aiin (72), al (40)` |

### Mode 2 (`M_DEL_MID`) & Mode 3 (`M_STRIP_EDGE`) Highlights

- **Mode 2 (`M_DEL_MID`)**: Top units are `s` (`n = 259`, `0.371`, `+0.324`), `'` (`n = 80`, `0.375`, `+0.275`), `f` (`n = 230`, `0.348`, `+0.265`), `i` (`n = 11,077`, `0.729` vs `0.486` random, `+0.244`).
- **Mode 3 (`M_STRIP_EDGE`, random-pair PPMI `= 0.0447`)**: Top initial units: `s` (`att = 0.869`, `2.11×`), `r` (`0.891`, `1.89×`), `l` (`0.887`, `1.89×`), `d` (`0.893`, `1.85×`), `qo` (`0.866`, `1.68×`); top final units: `l` (`0.639`, `2.22×`), `r` (`0.490`, `2.18×`), `y` (`0.382`, `1.77×`), `m` (`0.367`, `1.62×`). None approaches a planted optional edge marker (`5.78×–6.92×`).
