> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Report 104: could a Lavinde-type 1379 cipher, applied to Latin or Italian, produce Voynich-like text statistics?

Preregistered in `scripts104/PREREG104_LAVINDE_CIPHER.md` (PR #408, merged before any generator ran). Library `scripts104/lib104.py`; scripts `1040_scales.py` to `1044_report.py`; data `results104/` (`scales.json`, `grid_bede/`, `grid_dante/`, `posctrl.json`, `perm.json`, `summary.json`, `tables.md` with every setting, `metrics.png`). No decipherment claim, no assigned meaning.

## Verdict

**No, on these generators and this panel. Preregistered label: "No" (no setting reaches the low-entropy-plus-word-structure target J), valid because the positive control passed.**

- 54 settings (simple substitution, nulls 5-30% uniform or at word edges, five homophone schemes plus Lavinde's n/r variants, three abbreviation levels, ten nomenclator settings, 24 combinations), 30 seeds each, on Bede and on Dante: **no setting reaches J (H2, H3, mean word length, word-length SD, type/token, hapax within 3 Voynich own-half spreads), and none reaches the full 17-metric panel**. Best-by-D settings stay at D 8.2 to 9.9 against 0.96 for Voynich's own halves.
- **No setting reaches Voynich's low conditional entropy at all.** Voynich H2 is 2.607. The lowest H2 anywhere in either grid is the plain substitution (Bede 3.475, Dante 3.383); every mechanism raises it (nulls to 3.6-4.1, homophones to 3.5-5.5, abbreviation signs to 3.4-3.7, nomenclator to 3.4-3.9). A one-sign-per-letter bijection leaves every metric unchanged (encrypted Bede equals Bede on all 17), and the added Lavinde features add symbols or noise, they never merge letters. So low entropy and Voynich-like word structure cannot be had at once from this family; the part that can be had (Dante's word length 3.92 against 4.25) comes from the source language, not the cipher.
- The best setting per family is hardly distinguishable from plain substitution by the distance (D 8.2-8.9 for every family on both texts, table below), and every setting is separated from Voynich by the permutation test (p 0.0002, the floor at 5,000 draws). Voynich's own two halves: D 0.96, p 0.063 (not separable).
- What does move toward Voynich: abbreviation signs raise word-edge lock-in (Bede 0.0 to 0.375 at level 3, Dante 0.095 to 0.345; Voynich 0.344) and shorten words a little; nomenclator groups shorten the mean word length; word-length SD and entropy get worse in the same settings. Edge lock-in is partly by construction (an abbreviation sign such as -us sits only at word ends).
- What no setting can match: the entropies (H1 to H3 are 1 to 25 spreads off for plain substitution and worse for every feature), line closure (carry-over ratio 1.0 for every cipher against 0.32 for Voynich; a cipher on running text cannot create closed lines), the daiin-daiin repetition (identical adjacent words 0.0000 to 0.0006 against 0.0084; nulls and homophones make repeated words differ), type/token for the homophone and null families (far above 0.206).
- Positive control passed: hidden settings recovered 100% (Bede), 89% (Dante), 89% cross-text (Caesar on the Bede grid), with b, c and e kept apart (details below).

Limits: shape similarity is not tested here (round 100 owns it); this is a statement about these generator families on two texts with word spaces kept. It does not say Voynich is not enciphered.

## The project owner (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Plain-words explainer

- **Nulls** are signs that mean nothing. A scribe slips them between or around real signs so that letter counts and word lengths do not give the cipher away. Verified from the source record (`data101/cipher_alphabets_1379_1450/index.json` and README): Lavinde's book lists nulls under the heading "nichil habent importare" / "Nichil importantes" in keys 1, 2, 5, 8, 12, 14, 22, 23, 25, 27, with 5 to 9 signs per key (60 traced).
- **Many signs for the same letter** has two sources here. (1) Lavinde's book is a key book: 27 different keys (Meister 1906, pp. 171-175, from Vat. Arch. Collect. 393 f. 166-181), so the same letter has a different sign in different keys (verified: the keys are numbered 1-27 in the record). (2) **Homophones**: within a key, some letters have bracketed variant signs (verified: q in key 6, n and r in key 9, y and z in keys 15 and 17). Homophones hide how often a letter occurs. The 1401 Mantua key (Simeone de Crema), reported to use several signs for the vowels, is **reported, not verified in this round** (Meister 1902; HathiTrust blocked in round 101; Kahn's account not re-read).
- **Nomenclator**: an alphabet plus a list of code groups for names, titles and frequent words. Verified: keys 13 and 26 carry code groups that are letter pairs (README). Reported, not verified here: Kahn, *The Codebreakers*, treats Lavinde's book as the earliest surviving European nomenclator (page not checked); Meister 1906 pp. 21-23, the discussion of this system, was not read in this round (the scan is not in the checkout).
- The multi-letter signs (con, et) come from the round brief and were not re-verified against the Meister scan.

## What was built and how it was scored

Generators A to F (prereg) on `latin_bede` and `italian_dante` of corpus 10b (34,873 tokens each, Voynich page and line skeleton), word spaces kept, 30 seeds per setting. Panel of 17 metrics, imported from `lib10` (H1, H2, H3, word-length distribution, type/token, hapax, one-edit, adjacent-identical, repeated-bigram share), `scripts79` (edge lock-in) and `scripts70` (`mi_int`, round-70 G) plus new helpers (Zipf slope, first/last unit entropy, closure ratio). Scale s_m is the Voynich own-half spread (30 page halves, A minus B); z = (setting mean - Voynich full) / s_m; D = RMS of min(|z|, 10). Voynich values: H1 3.989, H2 2.607, H3 2.401, word length 4.25, type/token 0.206, hapax 0.687, edge lock-in 0.344, adjacent identical 0.0084, closure ratio 0.32.

### Controls

### Reference distances (D = RMS of clipped |z| over 17 metrics, scale = Voynich own-half spread)

| text | D | median abs z | metrics within 3 s | permutation p vs Voynich halves |
|---|---|---|---|---|
| Voynich own halves (A vs B, mean of 30) | 0.96 | - | - | 0.0630 |
| Bede (Latin) | 8.33 | 11.87 | 3/17 | 0.0002 |
| Dante (Italian) | 8.66 | 10.79 | 2/17 | 0.0002 |
| encrypted Bede (seed 1) | 8.33 | 11.87 | 3/17 | 0.0002 |
| shuffled Voynich (within page) | 2.82 | 0.00 | 14/17 | 0.0002 |
| Timm-style fake | 8.53 | 10.81 | 1/17 | nan |


Controls pass: Bede and Dante are far from Voynich, encrypted Bede equals Bede (bijection check), the shuffled Voynich keeps the character statistics (14 of 17 within 3 s; it misses only closure, the one-edit rate and the repeated-bigram share, which a shuffle destroys), Voynich's own halves are not separable (p 0.063). The Timm-style fake is also far (D 8.5). The permutation test for it was not run.

### Best setting per family, Bede

### bede: best setting per family (full-corpus means over 30 seeds)

| family | best setting (by D) | D | gap ratio | median abs z | within 3 s (of 17) | J within 3 s (of 6) | H2 | mean word len | TTR | perm p |
|---|---|---|---|---|---|---|---|---|---|---|
| Voynich | - | 0 | 0 | 0 | 17 | 6 | 2.607 | 4.25 | 0.206 | - |
| A simple substitution | A | 8.33 | 0.84 | 11.87 | 3 | 0 | 3.475 | 6.09 | 0.305 | 0.0002 |
| B + nulls | B_edge_05 | 9.22 | 1.47 | 16.86 | 1 | 0 | 3.664 | 6.41 | 0.458 | 0.0002 |
| C + homophones | C_lavinde | 8.54 | 1.06 | 13.61 | 2 | 0 | 3.605 | 6.09 | 0.377 | 0.0002 |
| D + abbreviation signs | D_L1 | 8.22 | 0.88 | 12.33 | 2 | 0 | 3.547 | 5.94 | 0.305 | 0.0002 |
| E + nomenclator | E_c10_len2 | 8.24 | 0.93 | 11.98 | 2 | 0 | 3.518 | 6.05 | 0.305 | 0.0002 |
| F combinations | F_04 | 8.43 | 1.11 | 11.87 | 1 | 0 | 3.613 | 5.83 | 0.305 | 0.0002 |

### Best setting per family, Dante

### dante: best setting per family (full-corpus means over 30 seeds)

| family | best setting (by D) | D | gap ratio | median abs z | within 3 s (of 17) | J within 3 s (of 6) | H2 | mean word len | TTR | perm p |
|---|---|---|---|---|---|---|---|---|---|---|
| Voynich | - | 0 | 0 | 0 | 17 | 6 | 2.607 | 4.25 | 0.206 | - |
| A simple substitution | A | 8.66 | 0.88 | 10.79 | 2 | 1 | 3.383 | 3.92 | 0.186 | 0.0002 |
| B + nulls | B_edge_05 | 8.79 | 1.34 | 11.82 | 2 | 1 | 3.588 | 4.13 | 0.282 | 0.0002 |
| C + homophones | C_lavinde | 8.65 | 1.05 | 10.77 | 2 | 2 | 3.512 | 3.92 | 0.227 | 0.0002 |
| D + abbreviation signs | D_L2 | 8.78 | 1.17 | 11.68 | 1 | 1 | 3.513 | 3.78 | 0.186 | 0.0002 |
| E + nomenclator | E_c20_len2_var3 | 8.66 | 1.13 | 10.90 | 1 | 1 | 3.595 | 3.97 | 0.187 | 0.0002 |
| F combinations | F_16 | 8.56 | 1.78 | 13.78 | 2 | 0 | 3.783 | 3.89 | 0.281 | 0.0002 |

D saturates (every setting has several metrics clipped at 10), so the table adds the **gap ratio** (mean over metrics of |setting - Voynich| / (|plain - Voynich| + s_m); below 1 means closer to Voynich than plain substitution). Plain substitution has the best gap ratio on both texts (0.84 Bede, 0.88 Dante); no family's best setting goes below it.

### Which metrics move toward Voynich and which away

Share of the family's settings whose |z| is below plain substitution A, and the mean change in |z| in brackets.

### bede: which metrics move toward Voynich (share of the family's settings whose |z| is below plain substitution A; mean change in |z|)

| metric | A |z| | B | C | D | E | F |
|---|---|---|---|---|---|---|
| H1 | 2.5 | 0.00 (+15.4) | 0.00 (+42.7) | 0.00 (+5.9) | 0.10 (+7.2) | 0.00 (+60.3) |
| H2 | 21.4 | 0.00 (+9.2) | 0.00 (+21.6) | 0.00 (+4.1) | 0.00 (+4.7) | 0.00 (+27.8) |
| H3 | 18.5 | 0.00 (+10.9) | 0.00 (+21.3) | 0.00 (+3.2) | 0.00 (+3.6) | 0.00 (+23.9) |
| mean_word_len | 33.3 | 0.00 (+22.5) | 0.00 (+0.0) | 1.00 (-6.3) | 1.00 (-7.9) | 0.71 (+0.4) |
| word_len_sd | 64.0 | 0.00 (+24.0) | 0.00 (+0.0) | 1.00 (-1.9) | 0.00 (+17.4) | 0.25 (+27.2) |
| share_len_le2 | 0.7 | 0.00 (+7.2) | 0.00 (+0.0) | 0.33 (+2.5) | 0.00 (+18.7) | 0.08 (+13.2) |
| share_len_ge8 | 119.1 | 0.00 (+54.4) | 0.00 (+0.0) | 1.00 (-17.9) | 0.50 (-2.8) | 0.50 (+13.3) |
| ttr | 11.9 | 0.00 (+42.8) | 0.00 (+37.8) | 0.00 (+0.0) | 0.40 (+0.2) | 0.00 (+39.7) |
| hapax | 3.7 | 0.00 (+16.6) | 0.00 (+14.6) | 0.00 (+0.0) | 0.40 (+0.3) | 0.00 (+19.3) |
| zipf_slope | 0.7 | 0.20 (+2.8) | 0.00 (+6.0) | 0.00 (+0.0) | 0.10 (+1.9) | 0.00 (+17.5) |
| first_unit_H | 11.7 | 0.00 (+10.0) | 0.00 (+19.9) | 0.00 (+7.5) | 0.00 (+17.8) | 0.00 (+37.2) |
| last_unit_H | 16.7 | 0.00 (+11.7) | 0.00 (+17.7) | 0.00 (+13.6) | 0.00 (+16.3) | 0.00 (+38.4) |
| edge_lockin | 8.8 | 0.00 (+0.0) | 0.00 (+0.0) | 1.00 (-6.1) | 0.60 (-0.9) | 0.79 (-3.0) |
| one_edit_adj | 16.5 | 0.00 (+0.5) | 0.17 (+0.4) | 0.33 (-0.2) | 0.90 (+0.3) | 0.58 (+1.2) |
| adj_identical | 8.4 | 0.00 (+0.0) | 0.00 (+0.0) | 0.00 (+0.0) | 0.60 (-0.0) | 0.00 (+0.0) |
| repeated_bigram | 3.2 | 0.00 (+11.4) | 0.00 (+11.0) | 0.00 (+0.0) | 0.40 (+1.1) | 0.00 (+9.0) |
| closure_ratio | 12.3 | 1.00 (-0.9) | 1.00 (-0.8) | 0.67 (-0.3) | 1.00 (-1.2) | 1.00 (-1.4) |

### dante: which metrics move toward Voynich (share of the family's settings whose |z| is below plain substitution A; mean change in |z|)

| metric | A |z| | B | C | D | E | F |
|---|---|---|---|---|---|---|
| H1 | 1.2 | 0.00 (+19.8) | 0.00 (+47.7) | 0.00 (+7.5) | 0.00 (+11.1) | 0.00 (+61.7) |
| H2 | 19.2 | 0.00 (+10.5) | 0.00 (+21.6) | 0.00 (+2.9) | 0.00 (+5.8) | 0.00 (+27.7) |
| H3 | 18.0 | 0.00 (+11.6) | 0.00 (+20.0) | 0.00 (+2.3) | 0.00 (+3.5) | 0.00 (+22.6) |
| mean_word_len | 6.0 | 0.40 (+3.5) | 0.00 (+0.0) | 0.00 (+2.4) | 0.40 (+1.3) | 0.25 (+1.9) |
| word_len_sd | 33.1 | 0.00 (+17.5) | 0.00 (+0.0) | 0.33 (+1.5) | 0.60 (+1.7) | 0.17 (+14.7) |
| share_len_le2 | 27.1 | 1.00 (-13.1) | 0.00 (+0.0) | 0.00 (+6.1) | 0.00 (+8.6) | 0.17 (+3.9) |
| share_len_ge8 | 20.6 | 0.00 (+32.8) | 0.00 (+0.0) | 1.00 (-2.5) | 0.00 (+0.0) | 0.42 (+15.7) |
| ttr | 2.3 | 0.00 (+27.3) | 0.00 (+20.5) | 0.00 (+0.0) | 0.20 (-0.0) | 0.00 (+29.3) |
| hapax | 7.6 | 0.10 (+6.4) | 0.33 (+5.2) | 0.00 (+0.0) | 0.40 (+0.1) | 0.08 (+10.7) |
| zipf_slope | 13.0 | 0.80 (-5.6) | 0.67 (-3.9) | 0.00 (+0.0) | 0.30 (-0.8) | 0.42 (+2.6) |
| first_unit_H | 12.2 | 0.00 (+10.2) | 0.00 (+15.3) | 0.00 (+6.8) | 0.00 (+10.7) | 0.00 (+28.3) |
| last_unit_H | 9.1 | 0.00 (+12.8) | 0.00 (+27.6) | 0.00 (+8.3) | 0.00 (+15.8) | 0.00 (+39.0) |
| edge_lockin | 6.4 | 0.00 (+1.6) | 0.00 (+0.8) | 1.00 (-3.4) | 0.30 (+0.1) | 0.46 (-0.4) |
| one_edit_adj | 9.4 | 0.00 (+4.4) | 0.00 (+2.5) | 0.67 (-3.6) | 0.20 (+3.1) | 0.38 (+3.2) |
| adj_identical | 8.0 | 0.00 (+0.3) | 0.00 (+0.4) | 0.00 (+0.0) | 0.50 (-0.0) | 0.00 (+0.3) |
| repeated_bigram | 11.7 | 0.60 (-3.0) | 0.83 (-3.3) | 0.00 (+0.0) | 0.20 (-1.1) | 0.71 (-3.5) |
| closure_ratio | 10.8 | 1.00 (-0.2) | 1.00 (-0.2) | 1.00 (-0.1) | 0.00 (+0.4) | 0.46 (+0.0) |

Reading: nulls (B) move no metric clearly toward Voynich on either text (closure by under 0.2 aside) (they lengthen words and inflate entropy and type/token); homophones (C) leave word length untouched, raise all entropies, type/token and hapax, and break the repeated-bigram share (0.18 to 0.05-0.00); abbreviation signs (D) shorten words, create edge lock-in, and raise entropy and the edge unit entropies; nomenclator (E) shortens mean word length and adds short words but raises word-length SD (Bede 2.88 to 3.7 at 40% coverage), first/last unit entropy (3.5 to 5.3 with one-sign groups) and H2. Combinations (F) inherit the worst of each. Closure moves by a tenth at most.

### Positive control

Hidden Lavinde-type texts with off-grid settings (nulls edge 0.13, nulls uniform 0.22 with 9 null signs, vowel3 plus n r, flat50, abbreviation levels 2 and 3 with held-out seeds, nomenclator 0.25 len 2, nomenclator 0.15 len 1 var 2), seeds 9001 and 9002, blind nearest-grid fit (standardised by the grid-wide SD of each metric):

| source on grid | family accuracy | confusion |
|---|---|---|
| Bede on Bede | 1.00 (18/18) | none |
| Dante on Dante | 0.89 | C to F once (vowel3 + n r), E to F once |
| Caesar on Bede (cross-text) | 0.89 | the two plain-substitution texts called E (Caesar's baseline differs from Bede's); B, C, D, E all correct |

Gate passed (at least 80% on both same-source runs; no B, C, E confusion). The method separates nulls (b) from homophones (c) from nomenclator (e), so the failure to reach Voynich is not an inability to see these mechanisms.

## Deviations from the preregistration

1. The permutation test is an **unpaired two-sample label permutation** on equal-token-count page halves (30 vs 30), not paired sign flips: the control skeletons do not pair page by page with Voynich (page sizes differ as multisets). The p floor is 1/5,001.
2. The **gap ratio** was added after D saturated (descriptive; the verdict uses the preregistered D, J and full-panel criteria only, which agree).
3. Hidden positive-control texts are 18 per source, not 20: plain substitution (A) has one specification.
4. In the Bede grid, setting `E_c40_len2_var3` needed more two-sign groups than the 576 pairs available; the generator falls back to a random three-sign group for the excess. (Dante did not hit this.) The Bede grid worker also stopped once, and was restarted; results are deterministic by seed, so this changes nothing.
5. Scale and D use the 10b `voynich_running` corpus; the Timm-style control uses `nulls.timm_tokens(voynich, 8)`.

## Limits

- Statistics only. The shape of the signs is round 100's question.
- Null rate, nomenclator coverage and the abbreviation lists are not in the data record and were swept or are illustrative. Word spaces are kept (real cipher texts may drop or disguise them). Latin and Italian sources only, two texts each.
- Edge lock-in from abbreviation signs is partly by construction.
- A single-sign-per-letter plus features key can never lower per-unit entropy; keys that merge letters (many-to-one) are a different generator family (rounds 76 and 83) and are not Lavinde-type as traced here.
