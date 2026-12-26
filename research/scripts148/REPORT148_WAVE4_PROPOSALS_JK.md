> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 148 — Wave-4 Proposals J & K: Equal 3-Slot Mechanism Test & Compression vs. Verbose Expansion Word-Cluster Entropy

**Source:** `PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx` (Wave-4 Proposals J & K, post-R146)  
**Preregistration:** [PREREG148_WAVE4_PROPOSALS_JK.md](PREREG148_WAVE4_PROPOSALS_JK.md)  
**Scripts:** [1481_controls_and_mechanisms.py](1481_controls_and_mechanisms.py), [1482_eval_voynich.py](1482_eval_voynich.py)  
**Outputs:** [controls_148.json](../results148/controls_148.json), [eval_148.json](../results148/eval_148.json), [wave4_proposals_jk_map.png](../results148/wave4_proposals_jk_map.png)  
**Scope:** Strictly structural, information-theoretic, and mechanistic simulation tests. Zero decipherment claims, zero assigned meanings, zero translations.

---

## Executive Summary

1. **All `3/3` Blind Separation Controls PASS Before Voynich (`results148/controls_148.json`):**
   - **`PC-VERBOSE-SEPARATION` (`PASS`):** Expanding 1 plaintext character into 1 Voynich-shaped slotted word (`M3a_verbose_char`, 3 homophones/letter) yields massive `K = 25` Ward word-cluster cross-entropy drop on held-out lines: **`dH2 = 0.3922 bits` (`z = +178.7`, `dH3 = 0.5767`, `ARI = 0.650`)** on Latin and **`dH2 = 0.4323 bits` (`z = +184.5`, `dH3 = 0.5523`, `ARI = 0.701`)** on Italian. Even 2-character bigram expansion (`M3b_verbose_bigram_it`) yields **`dH2 = 0.3038 bits` (`z = +139.3`, `dH3 = 0.3371`, `ARI = 0.226`)**.
   - **`PC-COMPRESSED-LOW-DH` (`PASS`):** Compressed 2-word phrase shorthand (`M1_shorthand`: `dH2 = -0.0185 / -0.0127`) and faceted 3-attribute slot codes (`M2a_barcode_topic`: `dH2 = 0.0319`; `M2b_barcode_markov`: `dH2 = 0.0467`) sit `0.35–0.44 bits` below verbose expansion (`>= 0.15` gate).
   - **`NC-BAG-WORDS` (`PASS`):** Shuffled English EWT sits cleanly at null (`dH2 = -0.0326, z = -0.09`, `gain_pos = 0.000`).
2. **Proposal K Verdict — `COMPRESSED_OR_FACETED_LOW_CLUSTER_ENTROPY` (Verbose Expansion Decisively Falsified):**
   - Across `K = 15, 20, 25, 30, 35` Ward word clusters, Voynich stays tightly bounded below `0.08 bits`:
     - **Full Voynich:** `K = 25 dH2 = 0.0747 bits` (`z = +16.9`, `dH3 = 0.0432`, `ARI = 0.067`; sweep `K = 15..35`: `0.060, 0.075, 0.075, 0.070, 0.067`).
     - **Inside Currier B alone:** **`K = 25 dH2 = 0.0453 bits`** (`z = +15.3`, `dH3 = -0.0009`, `ARI = 0.028`) — virtually identical to `M2b_barcode_markov` (`0.0467`) and `M2a_barcode_topic` (`0.0319`), and **`7×–10×` lower** than verbose 1-letter/bigram ciphers (`0.304–0.432` bits) and **`4×–6×` lower** than plain Latin/Italian/English prose (`0.176–0.297` bits)!
     - **Inside Currier A alone:** **`K = 25 dH2 = -0.0683 bits`** (`z = +3.2`, `ARI = 0.007`).
   - Crucially, in verbose 1-letter ciphers (`M3a`), trigram `dH3` **jumps `+0.12 to +0.18 bits` ABOVE** bigram `dH2` (`0.39 -> 0.58`, `0.43 -> 0.55`) because 3-letter plaintext sequences carry strong natural-language predictability; in Voynich, trigram `dH3` **DROPS BELOW** `dH2` (`0.075 -> 0.043` full, `0.045 -> -0.001` Currier B). This rules out 1-letter-per-word and 2-letter-bigram-per-word verbose ciphers ("shorter book" expansions).
3. **Proposal J Verdict — Faceted 3-Attribute Slot-Code (`M2`) Is the Sole Mechanism Activating Equal 3-Slot Context Prediction (`I ≈ M ≈ F`):**
   - **Voynich** achieves **`slot_balance = 0.930`** (`Full`: `I = +0.131, M = +0.141, F = +0.138`), **`0.855`** (`Currier A`: `+0.082 / +0.096 / +0.095`), and **`0.825`** (`Currier B`: `+0.155 / +0.135 / +0.128`), with `U2+S3 OFC = 0.958–0.968` and `WP_null z = -2.8 / -1.6` inside Currier A & B.
   - **Verbose ciphers (`M3a`, `M3b`):** `bal = 0.00` (`gain = -0.014..+0.051`) — homophonic codewords carry no additive subword neighbor context.
   - **Compressed 2-word shorthand (`M1`):** `bal = 0.00` (`M = +0.002..+0.004`) — the middle fusion slot collapses on unseen types.
   - **Natural prose (`Latin`, `Italian`, `English`):** Suffix-dominated (`bal = 0.12–0.24`, `M = +0.017..+0.031`).
   - **Faceted 3-attribute barcode (`M2a_barcode_topic` / `M2b_barcode_markov`):** The **only** tested mechanism activating all three slots simultaneously (`I = +0.079/+0.086`, **`M = +0.047/+0.046`**, `F = +0.071/+0.071`, `bal = 0.59 / 0.53`), while matching Voynich's `K = 25 dH2` (`0.032–0.047`), `U2+S3 OFC` (`0.970`), and `M2a` strict word-boundary cutoff (`WP_z = -1.7`). Because `M2a`'s `bal = 0.59` still trails Voynich's `0.83–0.93` (due to `M2a`'s larger 30-item multi-char medial pool vs Voynich's tighter medial slot), tightening the medial slot vocabulary in a topic+Markov faceted slot-code (`Proposal L`) is the sharpest remaining target.

---

## Full Comparison Table (Proposals J & K)

| Corpus / Mechanism | `types_30k` | `gain_pos` | `I / M / F` | `slot_bal` | `U2+S3 OFC` | `WP_z` | **`K=25 dH2` (`z`)** | `K=25 dH3` | `K=25 ARI` |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| **`Voynich FULL`** | **`6,336`** | **`+0.230`** | **`+0.131 / +0.141 / +0.138`** | **`0.930`** | **`0.958`** | `+1.9` | **`0.0747` (`+16.9`)** | **`0.0432`** | `0.067` |
| **`Voynich Currier B`** | `4,831` | **`+0.233`** | **`+0.155 / +0.135 / +0.128`** | **`0.825`** | **`0.968`** | **`-1.6`** | **`0.0453` (`+15.3`)** | **`-0.0009`** | `0.028` |
| **`Voynich Currier A`** | `3,261` | **`+0.143`** | **`+0.082 / +0.096 / +0.095`** | **`0.855`** | **`0.958`** | **`-2.8`** | **`-0.0683` (`+3.2`)** | `-0.0941` | `0.007` |
| `M2a_barcode_topic` | `9,070` | `+0.108` | **`+0.079 / +0.047 / +0.071`** | **`0.59`** | `0.970` | **`-1.7`** | **`0.0319` (`+1.7`)** | `0.0326` | `0.050` |
| `M2b_barcode_markov` | `9,133` | `+0.112` | **`+0.086 / +0.046 / +0.071`** | **`0.53`** | `0.974` | `+7.3` | **`0.0467` (`+21.8`)** | `0.0474` | `0.102` |
| `M1_shorthand_latin` | `11,814` | `+0.026` | `+0.008 / +0.002 / +0.020` | `0.00` | `0.977` | `+3.6` | `-0.0185` (`+2.7`) | `-0.0299` | `0.033` |
| `M1_shorthand_italian` | `12,062` | `+0.049` | `+0.026 / +0.004 / +0.031` | `0.00` | `0.979` | `-1.4` | `-0.0127` (`+6.8`) | `-0.0259` | `0.003` |
| `M3a_verbose_char_la` | `69` | `+0.051` | `+0.002 / +0.005 / +0.072` | `0.00` | `0.956` | `+2.6` | **`0.3922` (`+178.7`)** | **`0.5767`** | `0.650` |
| `M3a_verbose_char_it` | `95` | `+0.008` | `-0.016 / +0.033 / +0.017` | `0.00` | `0.962` | `-210.4` | **`0.4323` (`+184.5`)** | **`0.5523`** | `0.701` |
| `M3b_verbose_bigram_it` | `876` | `-0.014` | `-0.005 / +0.000 / -0.010` | `0.00` | `0.940` | `+0.6` | **`0.3038` (`+139.3`)** | **`0.3371`** | `0.226` |
| `NAT_latin_proiel` | `5,383` | `+0.152` | `+0.065 / +0.031 / +0.127` | `0.24` | `0.864` | `+0.7` | `0.1762` (`+38.0`) | `0.1903` | `0.128` |
| `NAT_italian_isdt` | `7,005` | `+0.192` | `+0.082 / +0.018 / +0.146` | `0.12` | `0.901` | `+1.7` | `0.2967` (`+106.4`) | `0.2771` | `0.232` |
| `NAT_english_ewt` | `5,542` | `+0.101` | `+0.029 / +0.017 / +0.086` | `0.20` | `0.797` | `+0.8` | `0.2492` (`+84.4`) | `0.2419` | `0.162` |
| `NC_bag_of_words` | `5,542` | `0.000` | `-0.003 / +0.005 / -0.004` | `0.00` | `0.794` | `+1.9` | `-0.0326` (`-0.1`) | `-0.0637` | `0.008` |

![Round 148 Wave-4 Proposals J & K Diagnostic Map](../results148/wave4_proposals_jk_map.png)
