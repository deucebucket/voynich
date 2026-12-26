> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration: Round 165, Proposal X (Wave 5j)

**Global non-Latin pre-1450 language and script-system control expansion: removing the Latin/Italian scope bias from K15 (issue #76)**

Locked 2026-11-26, before any Voynich number for this round was computed. Source: Gemini's Proposal X in the Wave-5 proposals ([removed], lines 160-175). Background: deep-research findings folder ([removed]) `Prompt28_global_nonlatin_corpora.md` (corpus inventory, licences, date traps), `Prompt26_nonlatin_symbol_systems.md` and `Prompt27_nonlatin_illustrated_herbals.md` (no machine-readable text corpora; symbol and image material only).

No decipherment, no meanings. Words are symbol strings that get counted. Every result is a number set against controls.

Owner hypothesis (the project owner, issue #76): [project hypothesis, see Research Questions in the ledger]

## What is new relative to K15 / C7

Most source texts here were already in round 15's 41-language pool (C7: nearest at 1.44 on the round-15 scale). Since round 119, K15 has been stated on the **R107_v2 D scale**, but only for Latin, Italian, five agglutinative languages (round 119) and five period European languages (round 163). This round puts the non-Latin pre-1450 pool on the same R107_v2 D scale. It adds three pre-1450 technical/medical texts (Arabic, Greek, Sanskrit) and handles unit choice (script type and romanization) explicitly.

## Data (all pre-1450 compositions; raw data git-ignored)

**Existing round-15 corpora** (`data15/corpora/*.json`, built by `scripts15/150_fetch.py` + `151_build.py`; licences in `data15/manifest15.json`):

| Representation | Source (date) | Units (round-15 scheme) | Tokens |
|---|---|---|---|
| `ARABIC_QURAN_VOC` / `_ABJAD` | Tanzil Qur'an (7th c.), CC BY 3.0 | `arabic_vocalized` (short vowels written as units) / `arabic_abjad` | 78,248 |
| `HEBREW_BIB_VOC` / `_ABJAD` | UD Ancient Hebrew PTNK (Masoretic text, pointing c. 10th c.), CC BY-SA 4.0 | `hebrew_vocalized` / `hebrew_abjad` | 80,000 |
| `SYRIAC_PESHITTA_ABJAD` | Peshitta NT (2nd-5th c.), CC0 | unpointed letters | 65,581 |
| `PERSIAN_SHAHNAMEH_ABJAD` | Ferdowsi, Shahnameh (c. 1010) | unpointed letters | 80,000 |
| `GREEK_NT` | PROIEL Greek NT, CC BY-NC-SA 3.0 | `greek` | 80,000 |
| `COPTIC_BOHAIRIC`, `COPTIC_SAHIDIC` | Bohairic NT (CC0); UD Coptic Scriptorium, Sahidic 4th-5th c. (CC BY 4.0) | `letters_bare` | 73,196; 24,006 |
| `ARMENIAN_CLASSICAL` | UD CAVaL (5th c.), CC BY-SA 4.0 | letters | 72,625 |
| `OLD_GEORGIAN` | UD Old Georgian GLC (5th-11th c.), CC BY-SA 4.0 | letters | 27,337 |
| `OCS` | PROIEL Old Church Slavonic (10th-11th c.) | `cyrillic_old` | 80,000 |
| `GEEZ_PHON` / `GEEZ_FIDEL` | Ge'ez Genesis + Psalms (ethiopic-bible-data, Apache-2.0 repo) | consonant + vowel-order units / one unit per fidel sign | 38,629 |
| `SANSKRIT_VEDIC_PHON` / `_AKSHARA` | UD Sanskrit Vedic, CC BY-SA 4.0 | `iast_phonemic` / `iast_syllabic` | 43,829 |
| `TIBETAN_CLASSICAL` | mDzangs blun (9th c. translation) | orthographic letters | 80,000 |
| `CHINESE_PINYIN` / `CHINESE_HANZI` | UD Classical Chinese Kyoto, CC BY-SA 4.0 | pinyin letters + tone unit (Unihan kMandarin) / one unit per character | 58,381 / 58,388 |
| `AKKADIAN` | UD Akkadian RIAO, CC BY-SA 4.0 | normalized transcription letters | 20,134 |

**New this round** (fetched by `scripts165/1650_fetch_global.py`, 2026-11-26, into git-ignored `data165/raw/`; built by `scripts165/common165.py`):

| Representation | Text (date) | URL / licence | Units | Tokens |
|---|---|---|---|---|
| `ARABIC_QANUN_ABJAD` | Ibn Sina, *al-Qanun fi al-tibb* (author d. 428 AH / 1037 CE) | OpenITI `0450AH` repo, `0428IbnSina.QanunFiTibb.Shamela0010706-ara1.completed`; OpenITI CC BY-NC-SA 4.0 | `arabic_abjad` (any harakat dropped); heading lines, page and milestone markers removed | 689,655 |
| `GREEK_DIOSCORIDES` | Dioscorides, *De materia medica* (1st c.) | First1KGreek `tlg0656.tlg001.1st1K-grc1.xml`; CC BY-SA 4.0 | `greek`; `<note>`, `<head>`, `<del>`, `<gap>` dropped | 94,226 |
| `SANSKRIT_CARAKA_PHON` / `_AKSHARA` | *Caraka-saṃhitā* (redaction before c. 4th c.) | SARIT `carakasamhita.xml` (IAST TEI); CC BY-SA 3.0 | `iast_phonemic` / `iast_syllabic`; `<label>`, `<note>`, `<rdg>` dropped (lemma kept) | 101,548 |

**Excluded or deferred, each with a data gate:**
- **Post-1450 or modern translations in the round-15 pool.** Excluded as proxies: Hindi, Kannada, Korean, Vietnamese, Turkish, Uyghur, Mongolian, Malay, Kabyle and Romani Bibles or wiki text; Greek Sphrantzes (post-1453, a Prompt28 date trap); Old East Slavic TOROT (11th-15th c. mixed, with no per-text date in the built corpus). *Gate:* a dated pre-1450 subset.
- **Old Turkic** (UD Old_Turkish-Clausal, 158 tokens), **Hittite** (1,564): too small. *Gate:* ≥ 17,489 tokens.
- **Late-Byzantine Greek 1204-1450**: TLG is paywalled; Open Greek dated coverage stops in the 13th c. (Prompt28). *Gate:* an openly licensed corpus.
- **Persian medical** (OpenITI Persian is thin and not mARkdown-compatible, Prompt28), **Syriac / Hebrew medieval medical**, **Armenian / Georgian / Ge'ez medical**: no open machine-readable corpus was found. *Gate:* any such corpus with ≥ 17,489 tokens and a stated licence.
- **Chinese Bencao**: Kanripo's licence is stated only by secondary sources, CText prohibits scraping, and the NTU *Bencaojing Jizhu* record states no licence. *Gate:* a primary-source licence.
- **Ge'ez TraCES** (no licence stated), **TITUS** (republication by permission only), **Digilib / Arak29 / Calfa** (no bulk route), **Codex Cumanicus**, **Middle Persian**: no open machine-readable text was found.
- **Non-Latin symbol tables** (Prompt26: siyaq, abjad numerals, alchemical Decknamen) and **illustrated herbals** (Prompt27) are not running-text corpora and are out of scope for this battery.

**Reference controls (European prose baselines):** `latin_bede` and `italian_dante` (`lib107.bede_words`, 34,873 tokens each).

## Unit representation (decided before any number; the romanization artefact is handled explicitly)

Every unit is one symbol. Unit schemes are the round-15 functions (`scripts15/world/romanize.py`), imported, not reimplemented. Where a script admits two natural carvings, both are tested: abjad vs vocalized; phonemic vs akshara / fidel; pinyin vs hanzi.

**The label artefact.** Several R107_v2 metrics are tied to Voynich glyph labels: `qo_o` and `ch_sh` (swap pairs), `mg_cov` / `mg_excl` (line-final `m`/`g`), `R_ls` / `bare_ratio` (line-initial `d s t y`), and spectrum and C3a features. A non-Latin script has none of those labels, so those metrics are undefined or zero and are capped at 10 in D. That inflates D for reasons of labelling, not structure. Round 79 showed the same kind of romanization artefact. Two arms are therefore run:
- **RANKMAP (primary, the verdict arm).** Each corpus's units are relabelled 1:1 by frequency rank onto the EVA unit inventory. The corpus unit of rank k becomes the Voynich unit of rank k. Voynich ranks are counted on the **FIT** half of the canonical split (seed 11901); this is the only Voynich information used before the controls, and EVAL is not touched. Corpus ranks are counted on the whole corpus stream; ties are broken by unit string. Units ranked beyond the Voynich inventory (72 FIT unit types) get fresh non-EVA labels `x<k>`. The relabelling is 1:1, so every label-free statistic is unchanged and every label-tied metric becomes defined. This gives each language its most favourable labelling. The references are rank-mapped too.
- **NATIVE (descriptive).** Native units, 10 blocks per representation. It reports `label_artefact = D_native − D_rankmap`.

## Shared instrument

This is the round-163 design, imported (`scripts163/1631_proposal_v.py`). The split is the round-119 canonical equal-token bifolium split (seed 11901). EVAL = 17,489 tokens. `sd_half` comes from `results119/r107v2_wave3_ac.json`. Each representation gets **30 blocks** of L = 17,489 contiguous words, with no wrap inside a block. A family is one source text; its representations share block offsets (seed `165000 + 100*family_index + b`). If the family stream has n ≥ 2L, blocks 0-14 lie in the first half of the stream and blocks 15-29 in the second half. Otherwise all 30 blocks are drawn over the whole stream (families `OLD_GEORGIAN`, `COPTIC_SAHIDIC`, `AKKADIAN` and both references). Each block is laid on the EVAL skeleton (`lib107.lay_text`). Per block (round-163 `job_full`): R107_v2 battery → D (`R119.eval_against_target`), the R50 M3b repetition, the marker-free R156 lag profile (z_lag2), and R144/R148 slot balance.

**Voynich reference values** (eval phase only): the EVAL battery (D target; h2, F1, wo_res1), EVAL slot balance and z_lag2. Voynich-side sd is `sd_half` for h2, F1 and wo_res1. For slot balance and z_lag2 it is the sd over 30 random bifolium splits (seeds 165200..165229). **Axis z** = (m_c − v) / sqrt(s_c² + s_v²), two-sided normal p. *Matches* means |z| ≤ 3; *divergent* means |z| > 3 and p_holm < 0.01.

## Controls (written to `results165/controls_165.json` before any Voynich value of this round; `eval` refuses if any gate fails)

| Control | Definition | Gate |
|---|---|---|
| **PC-OWN-HALF** (Voynich) | Canonical FIT vs EVAL battery, plus 30 random equal-token bifolium splits (seeds 165200..229), D with `sd_half` | canonical 14/14 constraints and D ≤ 1.20; ≥ 90% of splits D ≤ 1.20 |
| **PC-OWN-HALF-LANG** (power) | RANKMAP, each primary representation of a family with n ≥ 2L: D_own,i = D(battery of block i [first half], battery of block 15+i [second half]), i = 0..14. D_cross to every other source text's primary (and both references) uses its blocks 15..29 | for ≥ 80% of eligible primaries (≥ 10 eligible): mean D_own < 5.5 **and** mean D_own < nearest mean D_cross. Block-level identification accuracy reported |
| **PC-SCRIPT-SHIFT** | Paired blocks (same tokens), `ARABIC_QURAN_ABJAD`/`VOC`, `HEBREW_BIB_ABJAD`/`VOC`, `SANSKRIT_VEDIC_AKSHARA`/`PHON`, `SANSKRIT_CARAKA_AKSHARA`/`PHON`; metrics h2 and mean token length in units (`wl`); two-sided Wilcoxon signed-rank on 30 pairs; Holm over the 8 tests. Ge'ez fidel/phonemic and hanzi/pinyin are reported only (Mann-Whitney) | all 8 p_holm < 0.01 |
| **NC-SHUF** | Each primary (18 source texts): 30 seeds, the whole stream globally token-shuffled, one block at a random offset, RANKMAP, battery vs the **published** EVAL target (round 119) | FPR ≤ 0.05 per source text, FP = C10+ met **or** viable_3sd |
| **PC-KNOWN-FAR** | 30 RANKMAP blocks each of Bede and Dante vs the published target | D > 6.5 in ≥ 90% of blocks of each |
| **NC-FALSE-CLOSE** | same blocks | D < 5.5 in ≤ 5% |
| **PC-AXIS** | Bede RANKMAP blocks vs the published Voynich EVAL h2 2.6139 (sd 0.02715), F1 0.85428 (sd 0.0036), slot balance 0.776 (sd 0.025; round 163) | \|z\| > 3 on all three |

Own-shuffle nulls with ≥ 30 seeds: NC-SHUF (30 per source text; in eval also reported as D_shuffled mean, sd, z and ratio against the real corpus D), M3b and lag nulls (30 within-page shuffles per block), and the 30-split Voynich nulls.

## Verdicts (24 non-Latin representations, RANKMAP)

Tests: one-sided t on the 30 block Ds (round-163 `d_test`), with mean D > 6.0 ("separated") and mean D < 5.5 ("closes") each Holm over 24. The axis tests for slot balance, h2 and F1 are Holm over 72.
- **`INSTRUMENT_BLIND`**: any gating control fails. Voynich numbers are then printed without interpretation.
- **`NON_LATIN_CLOSER_MATCH`**: some representation has mean D < 5.5 (p_holm < 0.01) and below both references' mean D (it beats all European prose baselines), **or** it matches Voynich (|z| ≤ 3) on all three of h2, F1 and slot balance. This would trigger a dedicated follow-up round.
- **`GLOBAL_K15_CERTIFIED`**: controls pass, and **every** representation is separated (mean D > 6.0, p_holm < 0.01) **and** fails the slot-balance / h2 / F1 combination (divergent on at least one of the three).
- **`GLOBAL_K15_PARTIAL`**: anything else.

Reported, not gating: z_lag2 and wo_res1 axes, the C10+ met share, viable_3sd share, per-constraint met shares, NATIVE D and the label artefact, the D ranking, and M3b ratio.

## What the results would and would not mean

A null (`GLOBAL_K15_CERTIFIED`) extends K15 from a Western-European finding to the 18 pre-1450 non-Latin source texts here (abjad, alphabet, abugida and logographic scripts, each under its natural carvings), on the R107_v2 D scale. Narrowly, it says that none of these texts, written as is under any of the tested unit carvings, reproduces Voynich's statistical profile. It does not rule out:
- texts or languages not tested (see deferred);
- other carvings (e.g. Arabic letter-joining forms, Chinese Middle Chinese readings);
- an encoding, slot code or hybrid notation inspired by foreign books.

Nothing here assigns any meaning to Voynich glyphs.

## Files

- `scripts165/1650_fetch_global.py` (fetch), `scripts165/common165.py` (corpus loaders), `scripts165/1651_proposal_x.py` (`controls` → `results165/controls_165.json`; `eval` → `results165/eval_165.json`).
- Report: `scripts165/REPORT165_PROPOSAL_X_GLOBAL_NONLATIN_PRE1450.md`.
- Any fix found in controls-only smoke tests goes into `PREREG165_ADDENDUM_A.md`, merged before any Voynich evaluation. If a gate is changed after seeing controls fail, the preregistered verdict remains the verdict and the addendum verdict is reported alongside it.
