> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 165 Report: Proposal X. Global non-Latin pre-1450 languages and script systems against Voynich (K15, issue #76)

**Preregistration:** `scripts165/PREREG165_PROPOSAL_X_GLOBAL_NONLATIN_PRE1450.md`, PR #599, merged before any Voynich number for this round was computed. No addendum: every gating control passed on the first controls run.
**Source:** Gemini's Proposal X (Wave 5j). Background is in the deep-research findings folder ([removed]): `Prompt28_global_nonlatin_corpora.md` (inventory, licences, date traps), `Prompt26_nonlatin_symbol_systems.md` and `Prompt27_nonlatin_illustrated_herbals.md` (no running-text corpora).
**Scripts:**
- `1650_fetch_global.py`: fetch.
- `common165.py`: corpus loaders, using the round-15 unit schemes imported from `scripts15/world/romanize.py`.
- `1651_proposal_x.py`: `controls` writes `results165/controls_165.json`, then `eval` writes `results165/eval_165.json`.
- `1652_cap_audit.py`: exploratory, post hoc; writes `results165/cap_audit_165.json`.

Block-level rows are in `results165/blocks_165.json` and `results165/nc_shuf_blocks_165.json`.

No meanings are assigned. Words are symbol strings that get counted, and every result is a number set against controls.

Owner hypothesis (the project owner, #76): [project hypothesis, see Research Questions in the ledger]

## Verdict

**`GLOBAL_K15_CERTIFIED`** (the preregistered verdict; 7/7 gating controls pass).

All 24 representations were tested on the R107_v2 D scale: 18 pre-1450 source texts in abjad, alphabet, abugida and logographic scripts, each under its natural unit carvings. Every one is separated from Voynich: mean D 7.55–8.43 > 6.0, with p_holm ≈ 0 for each. Every one is also divergent (|z| > 3, p_holm < 0.01) on at least one of slot balance, h2 and F1. Most diverge on all three.
- No representation closes: D < 5.5 has p_holm = 1.0 for all 24.
- No representation matches Voynich on h2, F1 and slot balance together.
- The nearest non-Latin representations (OCS 7.55, unvocalized Qur'an Arabic 7.55, Vedic Sanskrit by akshara 7.64, Ibn Sina's *Qanun* 7.67) sit at about the same distance as the European baselines (Dante 7.83, Bede 7.95). None beats them by a margin that matters.

Read narrowly: no tested pre-1450 non-Latin text, written as is under any tested carving, reproduces Voynich's profile on this instrument. The strongest limit is the D-scale saturation described in §5. Most of the discriminating evidence comes from the unsaturated axes h2, F1 and slot balance, not from D itself.

## Data

Composition dates and sources:

| Representation | Source text (composition date) | Script type / units | Tokens |
|---|---|---|---|
| `ARABIC_QURAN_VOC` / `_ABJAD` | Tanzil Qur'an (7th c.), CC BY 3.0 | abjad with short vowels as units / consonant text | 78,248 |
| **`ARABIC_QANUN_ABJAD`** (new) | Ibn Sina, *al-Qanun fi al-tibb* (d. 1037). OpenITI `0450AH` GitHub, Shamela0010706; CC BY-NC-SA 4.0 | consonant text | 689,655 |
| `HEBREW_BIB_VOC` / `_ABJAD` | UD PTNK Masoretic text, CC BY-SA 4.0 | pointed / unpointed | 80,000 |
| `SYRIAC_PESHITTA_ABJAD` | Peshitta NT (2nd–5th c.), CC0 | unpointed | 65,581 |
| `PERSIAN_SHAHNAMEH_ABJAD` | Ferdowsi (c. 1010) | unpointed | 80,000 |
| `GREEK_NT` | PROIEL Greek NT | alphabet | 80,000 |
| **`GREEK_DIOSCORIDES`** (new) | *De materia medica* (1st c.). First1KGreek; CC BY-SA 4.0 | alphabet | 94,226 |
| `COPTIC_BOHAIRIC`, `COPTIC_SAHIDIC` | Bohairic NT (CC0); UD Scriptorium Sahidic, 4th–5th c. (CC BY 4.0) | alphabet | 73,196; 24,006 |
| `ARMENIAN_CLASSICAL` | UD CAVaL (5th c.) | alphabet | 72,625 |
| `OLD_GEORGIAN` | UD Old Georgian GLC (5th–11th c.), CC BY-SA 4.0 | alphabet | 27,337 |
| `OCS` | PROIEL Old Church Slavonic (10th–11th c.) | alphabet | 80,000 |
| `GEEZ_PHON` / `GEEZ_FIDEL` | Ge'ez Genesis + Psalms | consonant+vowel / one unit per fidel sign | 38,629 |
| `SANSKRIT_VEDIC_PHON` / `_AKSHARA` | UD Vedic | IAST phonemes / akshara | 43,829 |
| **`SANSKRIT_CARAKA_PHON` / `_AKSHARA`** (new) | *Caraka-saṃhitā*. SARIT TEI; CC BY-SA 3.0 | IAST phonemes / akshara (sandhi-joined written words) | 101,548 |
| `TIBETAN_CLASSICAL` | mDzangs blun (9th c.) | orthographic letters | 80,000 |
| `CHINESE_PINYIN` / `CHINESE_HANZI` | UD Classical Chinese Kyoto | pinyin + tone unit (modern reading) / one unit per character | 58,381 / 58,388 |
| `AKKADIAN` | UD RIAO royal inscriptions | normalized transcription | 20,134 |

The three new texts were fetched on 2026-11-26 into git-ignored `data165/raw/` (rebuild: `python3 scripts165/1650_fetch_global.py`). Their sha256 values are in `data165/raw/fetch_log.json`. The other corpora are round-15 corpora in `data15/corpora/` (rebuild: `scripts15/150_fetch.py` + `151_build.py`).

**Deferred or excluded, with data gates (sources checked in Prompt28 and locally):**
- **Excluded as post-1450 or modern translations:** the Hindi, Kannada, Korean, Vietnamese, Turkish, Uyghur, Mongolian, Malay, Kabyle and Romani Bibles or wiki text; Greek Sphrantzes (post-1453); Old East Slavic TOROT (11th–15th c. mixed, with no per-text date in the built corpus).
- **Too small:** Old Turkic (UD Old_Turkish-Clausal, 158 tokens) and Hittite (1,564). Gate: at least 17,489 tokens.
- **Late-Byzantine Greek 1204–1450:** TLG is paywalled, and Open Greek's dated coverage stops in the 13th c.
- **Medical texts in Persian, Syriac, medieval Hebrew, Armenian, Georgian and Ge'ez:** no open machine-readable corpus was found.
- **Chinese Bencao:** Kanripo's licence is stated only on secondary sources, CText's terms of service prohibit scraping, and the NTU *Bencaojing Jizhu* record states no licence.
- **Other sources with no usable route:** TraCES (no licence stated), TITUS (permission only), Digilib, Arak29 and Calfa (no bulk route). No machine-readable open text was found for Codex Cumanicus or Middle Persian.
- **Out of scope:** the non-Latin symbol tables (siyaq, abjad numerals, Decknamen; Prompt26) and the illustrated herbals (Prompt27) are not running text.

**Unit carving (preregistered).** Abjad and vocalized forms, phonemic and akshara/fidel forms, and pinyin and hanzi forms were each tested. The primary arm is **RANKMAP**: each corpus's units are relabelled 1:1 by frequency rank onto the EVA units of the Voynich FIT half, so that the R107_v2 metrics tied to particular glyph labels (`qo_o`, `ch_sh`, `mg_*`, `R_ls`) are defined for every script. The NATIVE arm keeps the native units and is descriptive.

## 1. Controls

All seven gating controls were computed before any Voynich value of this round. The controls phase took 3,781 s; the mean block took 34 s on a shared, loaded machine.

| Control | Gate | Result |
|---|---|---|
| **PC-OWN-HALF** (Voynich FIT vs EVAL) | canonical 14/14 and D ≤ 1.20; ≥ 90% of 30 splits D ≤ 1.20 | **PASS.** Canonical D 0.983, 14/14. 30 splits: mean D 1.008 [0.976, 1.061]; 30/30 ≤ 1.20; 30/30 meet 14/14 |
| **PC-OWN-HALF-LANG** (first half vs second half of each language, 15 eligible primaries × 15 block pairs) | ≥ 80% with mean D_own < 5.5 and D_own < nearest other text | **PASS.** 14/15 = 0.93. D_own 4.18–5.39, against nearest-other D_cross 5.37–6.57. Block-level identification accuracy 0.858. The one failure is Caraka phonemic (D_own 6.07 vs Ge'ez 5.93) |
| **PC-SCRIPT-SHIFT** (paired blocks, Wilcoxon, Holm over 8) | all p_holm < 0.01 | **PASS.** All 8 have p_holm ≤ 1.7e-6. h2, abjad → vocalized: Arabic 3.86 → 3.23, Hebrew 3.77 → 3.63. h2, akshara → phonemic: Vedic 4.74 → 3.59, Caraka 5.16 → 3.61. Mean units per token, abjad → vocalized: Arabic 4.26 → 7.47, Hebrew 3.82 → 6.31. Units per token, akshara → phonemic: Vedic 2.65 → 5.40, Caraka 4.48 → 10.39 |
| **NC-SHUF** (18 texts × 30 global token shuffles vs published target) | FPR ≤ 0.05 each (FP = C10+ met or viable_3sd) | **PASS.** 16 texts at 0.000; Qur'an-vocalized and Coptic Sahidic at 0.033 (1/30, C10+ met by chance). Shuffled wo_res1 is −0.0007 to +0.0006 (sd 0.0012–0.0023) |
| **PC-KNOWN-FAR** (Bede, Dante, RANKMAP) | D > 6.5 in ≥ 90% | **PASS.** Bede 7.95 ± 0.12, Dante 7.83 ± 0.12, 100%. NATIVE: 7.87 / 7.79 |
| **NC-FALSE-CLOSE** | D < 5.5 in ≤ 5% | **PASS.** 0% |
| **PC-AXIS** (Bede vs published Voynich h2, F1, slot balance) | \|z\| > 3 on all three | **PASS.** z_h2 +31.3, z_F1 −91.8, z_slot −8.1 |

Reported pairs (not gating): Ge'ez fidel vs phonemic has h2 4.61 vs 3.56; hanzi vs pinyin has h2 4.07 vs 2.66 (Mann-Whitney p ≈ 3e-11 for each).

Read together, the positive controls show three things. The battery places each language's held-out half nearer its own other half than any other text in 93% of texts. It is sensitive to the choice of script carving. And Voynich's own halves sit at D ≈ 1. Note that `sd_half` is itself calibrated on Voynich half-splits, so a Voynich own-half D near 1 is partly true by construction.

## 2. Voynich reference values (EVAL half, 17,489 tokens; computed after the controls)

| Measure | Voynich EVAL | Voynich sd |
|---|---|---|
| h2 | 2.6139 | 0.0272 (`sd_half`) |
| F1 | 0.8543 | 0.0036 (`sd_half`) |
| slot balance (R144/R148) | 0.795 | 0.0245 (30 splits) |
| z_lag2 (first-unit recurrence) | 7.18 (z_lag1 2.34) | 0.70 (30 splits) |
| wo_res1 (C10+) | 0.0176 | 0.0069 |

The EVAL battery matches the published round-119 target to within 5e-6. Slot balance and z_lag2 differ from round 163's values (0.776 and 4.81) because of the null seeds: slot balance uses 100 permutations, and the lag null uses 30 within-page shuffles with this round's seeds. Every corpus is scored against these values with the split sd shown.

## 3. Results: 24 non-Latin representations against Voynich (RANKMAP, 30 blocks each)

Notes on the columns:
- Axis z uses the pooled sd. The 72 axis tests are Holm-corrected, and every |z| > 3 shown has p_holm < 0.01.
- D > 6.0 has p_holm ≈ 0 for all 24.
- **Bold** marks the one axis inside ±3.

| Representation | D (mean ± sd) | NATIVE D | z slot | z h2 | z F1 | C10+ met | z_lag2 (corpus mean) |
|---|---|---|---|---|---|---|---|
| OCS | 7.55 ± 0.19 | 7.49 | **−1.55** | +23.9 | −8.2 | 0.00 | −1.38 |
| ARABIC_QURAN_ABJAD | 7.55 ± 0.16 | 7.62 | −4.26 | +35.4 | −65.1 | 0.00 | +2.78 |
| SANSKRIT_VEDIC_AKSHARA | 7.64 ± 0.11 | 7.61 | −13.7 | +34.9 | −27.2 | 1.00 | +4.77 |
| ARABIC_QANUN_ABJAD | 7.67 ± 0.20 | 7.79 | −6.43 | +27.5 | −14.7 | 0.00 | +1.37 |
| CHINESE_HANZI | 7.67 ± 0.17 | 7.86 | −32.4 | +10.3 | +12.9 | 0.00 | −2.72 |
| GEEZ_FIDEL | 7.67 ± 0.08 | 7.76 | −3.47 | +71.5 | −7.7 | 1.00 | −1.89 |
| ARMENIAN_CLASSICAL | 7.74 ± 0.14 | 7.87 | −3.25 | +38.7 | −38.6 | 0.20 | −2.11 |
| PERSIAN_SHAHNAMEH_ABJAD | 7.79 ± 0.08 | 7.79 | −6.07 | +39.8 | −18.5 | 0.00 | +0.80 |
| SYRIAC_PESHITTA_ABJAD | 7.79 ± 0.21 | 7.88 | −6.95 | +28.7 | −45.6 | 0.00 | +1.88 |
| *italian_dante (ref)* | *7.83 ± 0.12* | *7.79* | *−9.62* | *+28.2* | *−8.4* | *0.00* | *−5.34* |
| GEEZ_PHON | 7.84 ± 0.14 | 7.86 | −4.73 | +31.8 | −59.9 | 0.00 | −0.20 |
| HEBREW_BIB_ABJAD | 7.85 ± 0.15 | 7.76 | −8.85 | +38.7 | −15.1 | 0.00 | +2.27 |
| SANSKRIT_CARAKA_AKSHARA | 7.87 ± 0.17 | 7.99 | −17.9 | +55.3 | −24.1 | 0.07 | +7.63 |
| SANSKRIT_VEDIC_PHON | 7.87 ± 0.06 | 7.81 | −4.00 | +34.5 | −81.9 | 0.00 | +3.53 |
| OLD_GEORGIAN | 7.92 ± 0.13 | 7.90 | −7.16 | +34.4 | −197 | 0.00 | +1.03 |
| HEBREW_BIB_VOC | 7.95 ± 0.15 | 7.85 | −7.78 | +33.2 | −18.8 | 0.00 | +2.48 |
| GREEK_NT | 7.95 ± 0.17 | 8.03 | −9.21 | +27.0 | −21.9 | 0.00 | −1.45 |
| *latin_bede (ref)* | *7.95 ± 0.12* | *7.87* | *−8.37* | *+31.3* | *−91.8* | *1.00* | *−4.11* |
| GREEK_DIOSCORIDES | 8.03 ± 0.11 | 8.02 | −9.55 | +30.0 | −7.7 | 0.00 | −1.75 |
| CHINESE_PINYIN | 8.04 ± 0.06 | 8.06 | −32.4 | **+1.34** | +13.1 | 0.00 | −2.39 |
| ARABIC_QURAN_VOC | 8.05 ± 0.12 | 8.06 | −3.61 | +21.5 | −46.2 | 0.00 | +3.28 |
| COPTIC_SAHIDIC | 8.08 ± 0.06 | 8.07 | −12.3 | +39.2 | −231 | 0.00 | +2.11 |
| SANSKRIT_CARAKA_PHON | 8.21 ± 0.18 | 8.30 | −8.43 | +18.5 | −15.0 | 0.53 | +5.01 |
| COPTIC_BOHAIRIC | 8.26 ± 0.11 | 8.32 | −7.85 | +26.6 | −135 | 0.00 | −2.95 |
| AKKADIAN | 8.43 ± 0.08 | 8.44 | −13.2 | +34.2 | −202 | 0.00 | +7.68 |
| TIBETAN_CLASSICAL | 8.43 ± 0.11 | 8.55 | −17.4 | +34.2 | −8.1 | 0.00 | −2.15 |

Observations:
- **h2 is the most robust separator.** Every representation except pinyin has h2 at least 10 sd above Voynich. Its value is 3.2–5.2 bits against 2.61, and both the vocalized and the unvocalized abjad forms stay high. Dropping vowels (abjad) *raises* h2 (Arabic 3.23 → 3.86), which moves it away from Voynich. Pinyin (h2 2.66) is the only representation that matches Voynich's h2. It fails on F1 (0.973 vs 0.854, z +13.1) and on slot balance (0.000 vs 0.795, z −32.4), because a syllable written as a word is fully predictable at its boundary and has no three-slot structure. This is the round-79 pattern.
- **Slot balance:** only OCS (0.613, z −1.55) falls inside ±3. It is divergent on h2 (+23.9) and F1 (−8.2).
- **C10+** is met in all blocks of Vedic akshara, Ge'ez fidel and Bede, and in 53% of Caraka phonemic blocks. The European baselines show the same: natural word order sometimes lands inside Voynich's mild C10+ band.
- **The R156 lag-2 axis (reported only):** Voynich's z_lag2 of 7.18 is matched in size by Caraka akshara (+7.63) and Akkadian (+7.68). In both, frequent repeated initial syllables or units recur at lag 2. Most texts sit between −3 and +5.
- **The label artefact is small:** NATIVE − RANKMAP D lies between −0.09 and +0.29. Labels are not what keeps these scripts far, because the label-tied metrics sit at the cap either way (see §5).

**Own-shuffle nulls (30 global token shuffles per text, D against EVAL):**
- D_real / D_shuffled ratio: 0.97–1.06.
- z: −2.9 to +26 (pinyin +26.3, Tibetan +5.3, Akkadian +4.7; OCS −2.9, Vedic phonemic −2.6, Old Georgian −2.2).

Word order therefore moves no text meaningfully closer to Voynich on D. This is another symptom of the D saturation below.

## 4. Verdict tests (preregistered)

- **Separated** (mean D > 6.0, one-sided t, Holm over 24): 24/24, p_holm ≈ 0. The smallest t is 45.5.
- **Closes** (mean D < 5.5 and below both references): 0/24 (p_holm = 1.0).
- **Matches on h2, F1 and slot balance together:** 0/24. The best cases match on one axis each: OCS on slot balance, pinyin on h2.
- **Fails the combination** (divergent on ≥ 1 of the 3 axes, p_holm < 0.01): 24/24.

The verdict is therefore **`GLOBAL_K15_CERTIFIED`**, with no addendum.

## 5. Limits

1. **The R107_v2 D is largely saturated for natural text.** This inherits from rounds 119 and 163, and the exploratory, post hoc `1652_cap_audit.py` quantifies it. For every corpus, 13.3–16.9 of the 25 metrics are at the |z| cap of 10 or undefined against EVAL:
   - always capped: `closure`, `F1`, `R_ls`, `mg_excl`, `ch_sh`, both label metrics, and `phi_ex`;
   - capped in ≥ 95% of blocks: `h2`, `nwce_pp`, `qo_o`, `later_rarer`, `bare_ratio`.

   The caps alone put a floor of about 7.3–8.2 under D. That is why all corpora, Bede, Dante and the shuffled texts land at 7.5–8.4. In this regime the D > 6.0 test is near-automatic for natural language. The positive control shows D still separates languages from each other at the 4–6.5 level (own half 4.2–5.4, nearest other text 5.4–6.6). But that gap is narrow, and D cannot rank how far each language is from Voynich. **The verdict rests on the unsaturated axes (h2, F1, slot balance), where every representation's largest axis divergence is |z| ≥ 18.4 and 22/24 diverge on all three (OCS and pinyin each match one axis).** A cap-free distance (per-metric z without ZCAP, or a rank-based distance) is the natural follow-up.
2. **Pre-1450 is the composition date, not always the witness or edition.** Pointed Hebrew carries Masoretic pointing (c. 10th c.). The Bohairic NT, Syriac Peshitta and Ge'ez texts come from modern editions of ancient texts. Classical Chinese pinyin is a modern reading, and Middle Chinese readings were not tested. The Qanun is a modern Shamela edition (unvocalized; editor notes not separable in mARkdown, though none were visible in the text body).
3. **Corpus size.** Old Georgian, Sahidic Coptic and Akkadian are shorter than 2 × 17,489 tokens. Their 30 blocks overlap heavily, so their block sd understates real variation. They are also not in the own-half control. The Ge'ez and Vedic halves are only about 1.8k tokens longer than one block.
4. **Genre.** Most non-medical sources are scripture or chronicle. Medical or technical text is represented only by Ibn Sina, Dioscorides and Caraka, and those three behave like their scripture-language siblings: Qanun 7.67 vs Qur'an abjad 7.55; Dioscorides 8.03 vs Greek NT 7.95; Caraka 7.87–8.21 vs Vedic 7.64–7.87.
5. **Not tested:** encodings, slot codes, hybrid notations, other carvings (Arabic joining forms, Middle Chinese, Tibetan syllable-as-word), and every deferred corpus listed above.
6. **Two descriptive code fixes in the eval phase.** Both were in the evaluation script, made after the controls passed and before any verdict was read. (a) An M3b ratio stored as JSON `null` (infinite ratio) broke `np.nanmean`, so `None` is now treated as NaN for the descriptive `m3b_ratio_mean`. (b) The same was done for undefined battery metrics in `key_metrics_mean`. Neither touches a gate, D, an axis z or the verdict logic.

## 6. Convergence summary (for `hypotheses/convergence.md`, K15/C7)

Round 165 (Proposal X, #76) put 24 representations on the R107_v2 D scale: 18 pre-1450 non-Latin source texts, comprising Qur'an and Ibn Sina's *Qanun* Arabic, Hebrew, Syriac, Persian, Greek NT and Dioscorides, Coptic, Armenian, Old Georgian, OCS, Ge'ez, Vedic and Caraka Sanskrit, Tibetan, Classical Chinese and Akkadian. Each was tested under abjad/vocalized, phonemic/akshara and pinyin/hanzi carvings and under a 1:1 rank-relabelling onto EVA, with 7/7 controls passing. All 24 are separated (D 7.55–8.43 vs Dante 7.83 and Bede 7.95), and all diverge from Voynich on h2, F1 or slot balance (h2 +10 to +71 sd for all but pinyin, which fails F1 +13 and slot balance −32). K15 therefore holds globally (`GLOBAL_K15_CERTIFIED`). The caveats are that D is cap-saturated for natural text (13–17 of 25 metrics at the cap), so the axes carry the result, and that encodings and the deferred corpora are untested.
