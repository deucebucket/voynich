> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration: Round 163, Proposal V (Wave 5h)

**Pre-1450 chant / Volpiano music test (#87, DR-10) and period-matched language / real code-switching recertification (K15 / K16, DR-08_09)**

Locked 2026-11-26, before any Voynich number for this round was computed. Source: Gemini's Proposal V in the Wave-5 proposals ([removed], lines 125-143). Background: deep-research findings folder ([removed]) `DR-10_chant_music_corpora.md`, `DR-08_09_code_switched_period_corpora.md`, `Prompt24_iberian_occitan_corpora.md`, `Prompt28_global_nonlatin_corpora.md`.

No decipherment, no meanings. Notes, syllables and words are symbols that get counted. Every result is a number set against controls.

Owner hypotheses:
- #87 (the project owner): [project hypothesis, see Research Questions in the ledger]
- #66 (the project owner, `americas-language-mixed-with-latin`): [project hypothesis, see Research Questions in the ledger]; (`code-switching-runs`): [project hypothesis, see Research Questions in the ledger]

## Data actually obtained (fetched by `scripts163/1630_fetch_period_corpora.py`, 2026-11-26; raw files git-ignored under `data163/raw/`)

| Key | Resource | Licence (as stated) | Use |
|---|---|---|---|
| cantus | CantusCorpus v1.0 (DACT; Cantus Index snapshot 2025-05-20), `chants.csv` + `sources.csv`, GitHub release v1.0 | CC BY-NC-SA 4.0 | Arm 1 |
| pceec2 | PCEEC2 (Santorini 2022), parsed `.psd` | same terms as the 2006 OTA release | Arm 2 (code-switching, Middle English letters) |
| rem | ReM v2.1 (Middle High German, 1050-1350), TEI, Zenodo 13982324 | CC BY-SA 4.0 | Arm 2 |
| diakorp | DIAKORP v5 via HistCorp (Zenodo 10013189), with dated headers | CC BY-NC-SA 4.0 | Arm 2 (Old Czech, cut at 1438) |
| osta | OSTA / HSMS Old Spanish Textual Archive (GitHub), plus codex date tables | CC BY-NC-SA 4.0 | Arm 2 (Castilian, cut at 1450) |

**Checked but not obtainable by a small legal script. These legs are DEFERRED, each with a data gate:**
- **CMEPV** (Middle English bulk XML). quod.lib.umich.edu answers scripted clients with HTTP 403. *Gate:* a CMEPV XML dump obtained under Michigan terms. Stand-in for this round: monolingual 15th-century English letters from PCEEC2 (see below).
- **Digital Florentine Codex** (Getty). The site states no bulk-download licence. The only local Florentine text, `data15/corpora/nahuatl_florentine.json`, is a 2,105-token extract. That is too small for 30 blocks at the size used here. *Gate:* at least 20,000 tokens of Florentine Codex Nahuatl under a stated licence that allows statistical use. Until then the Nahuatl positive-control leg is **DEFERRED**, so the verdict `K15_K16_CERTIFIED` cannot be reached this round (see Arm 2).
- **STB Old Czech, CORDE, OVI, BFM, Corpus Gysseling.** These are search-only, or no bulk licence was found (DR-08_09). Not used.
- **Switch-tagged macaronic texts** (Wenzel sermons, Wright accounts, Carmina Burana, Codex Cumanicus). DR-08_09 finds no openly downloadable switch-tagged corpus. *Gate:* any machine-readable pre-1450 macaronic text with switch boundaries. The only real switch encoding available is PCEEC2's `(FOREIGN (FW ...))` constituents, the parsed-corpus form of the CEEC `(\ ... \)` bracketing.
- **GregoBase** (optional in the proposal; modern editions, no manuscript dates). Not used.

## Corpora built (`scripts163/common163.py`; cached in git-ignored `data163/corpora/`)

**Arm 1. CantusCorpus.** A chant counts as pre-1450 if its source has `num_century <= 14`, or `num_century == 15` with a century string that is explicitly first-half (`1st half`, `first half`, `1400-1425`, `1425-1450`, `c. 1400`, `early 15th`). Chants are ordered by (source link, folio number and recto/verso, sequence). Each chant is one line and each source one document.
1. **`CHANT_TEXT_OCC`**: `full_text` non-empty, raw occurrences, letters a-z with Latin folding (j→i, v→u). This is the occurrence-level repetition control.
2. **`CHANT_TEXT_TYPE`**: the same, keeping only the first occurrence of each `cantus_id` (type-level).
3. **`VOLP_SYL`**: Volpiano melodies with at least 20 notes. A token is a syllable (split at runs of ≥ 2 hyphens) and the units are pitch letters `89abcdefghjklmnopqrs`. Liquescent capitals are folded to their pitch. Clef, barlines and accidental signs are dropped.
4. **`VOLP_WORD`**: the same melodies, with a token = the melody over one text word (split at runs of ≥ 3 hyphens).

**Arm 2.**
- `MHG_REM`: all ReM v2.1 texts, the diplomatic `<w>` surface (combining marks stripped, ſ→s).
- `OLDCZECH_LE1438`: DIAKORP texts whose `originDate` range ends at or before 1438, diacritics kept.
- `OLDSPANISH_LE1450`: OSTA codices with `formato = manuscrito`, `SPDT-fin <= 1450`, and every work catalogued as `castellano`. Semi-paleographic text, expansions kept, editorial tags dropped.
- `ME_LETTERS_MONO_LE1500`: PCEEC2 letters dated ≤ 1500 that contain no foreign token (Middle English; stand-in for CMEPV).
- `PCEEC2_CS_LE1500`: PCEEC2 letters dated ≤ 1500 that contain at least one foreign-language passage, kept in full (real Latin/French-English code-switching).

**Reference controls:** `latin_bede` and `italian_dante` (`lib107.bede_words`), the round-119 / round-152 yardstick languages.

## Shared instrument: blocks on the Voynich EVAL skeleton

The split is the round-119 canonical equal-token bifolium split (seed 11901). EVAL = 17,489 running tokens. `sd_half` comes from `results119/r107v2_wave3_ac.json`.

For every corpus there are **30 blocks** (seed `163000 + 100*corpus_index + b`). A block is the contiguous run of 17,489 words of the corpus stream starting at a uniform random offset (cyclic if the stream is shorter). It is laid on the EVAL skeleton with `lib107.lay_text`. Per block:
- **R107_v2:** `lib107.battery(block, [])` → `R119.eval_against_target` → **D**, constraints met, z of each metric. As in rounds 119 and 152, the two label metrics are NaN for text corpora and are capped.
- **R50 repetition detector (M3b, `scripts50/common50.py`):** the share of tokens covered by a word 3-gram that occurs at least twice on the same page, against a within-page word shuffle (30 seeds). It gives ratio, z and one-sided normal p. **Detection** follows the round-50 rule: ratio ≥ 1.5 and p < 0.01.
- **R156 lag-2 (marker-free form):** the count of same-page token pairs (i, i+k) whose first units are equal, for k = 1..12. Pairs never span a `brk`. Null: within-page shuffle (30 seeds), z per lag. The axis value is **z_lag2**; z_lag1 and the alternation index z_lag2 − z_lag1 are reported. Round 156's `qo`-marker lag profile is reported for Voynich as description only.
- **R144 / R148 slot balance:** `144_controls.eval_positional_semantics(block words, min_freq=5, n_perm=100)`, then the round-148 rule: balance = min/max(gain_init, gain_med, gain_final) if min > 0.005 and max > 0.01, else 0.

**Voynich reference values** (computed only after the controls pass): the EVAL battery, and M3b ratio, z_lag2 and slot balance on EVAL. The Voynich-side sd is `sd_half` for R107_v2 metrics. For M3b ratio, z_lag2 and slot balance it is the sd over the EVAL halves of 30 random equal-token bifolium splits (seeds 163200..163229).

**Axis comparison.** For a corpus c with block mean m_c and block sd s_c, and Voynich value v with sd s_v: z = (m_c − v) / sqrt(s_c² + s_v²), with a two-sided normal p. *Divergent* means |z| > 3 and p_holm < 0.01. *Matches* means |z| ≤ 3.

**D tests.** One-sided, on the 30 block Ds: t = (mean D − threshold) / (sd / √30), normal p.

## Controls (all computed and written to `results163/controls_163.json` before any Voynich value; the script refuses to evaluate Voynich if a gating control fails)

| Control | Definition | Gate |
|---|---|---|
| **PC-VOLPIANO-REPEAT** | M3b detection on the 30 blocks of each of `VOLP_SYL`, `VOLP_WORD`, `CHANT_TEXT_OCC`. Per block, Holm over the 3 representations, then detect if ratio ≥ 1.5 and p_holm < 0.01 | power ≥ 0.85 for **each** of the 3 |
| **NC-SHUF-TOKEN** | Each of the 3: 30 seeds, the corpus stream globally token-shuffled, then one block, then M3b | FPR (detections) ≤ 0.05 each |
| **NC-SHUF-MELODY** | `VOLP_SYL`, `VOLP_WORD`: 30 seeds, the notes of a block pooled and re-dealt into tokens of the same lengths | FPR ≤ 0.05 each |
| **PC-LAG2** | 30 Bede blocks with a planted lag-2 recurrence: in each line, for token i (prob 0.25) the first unit of token i+2 (same line) is set to the first unit of token i | z_lag2 ≥ 3 in ≥ 80% of blocks |
| **NC-LAG2** | 30 Bede blocks, each word-shuffled within page (fresh seed) | z_lag2 ≥ 3 in ≤ 5% |
| **PC-KNOWN-FAR** | 30 blocks each of `latin_bede`, `italian_dante` | D > 6.5 in ≥ 90% of blocks of each |
| **NC-FALSE-CLOSE** | the same blocks | D < 5.5 in ≤ 5% |
| **PC-D-CLOSE** | instrument sanity, as in round 119: 30 random equal-token bifolium splits (seeds 163200..163229), D(FIT_s battery vs EVAL_s battery, `sd_half`) | D < 5.5 in ≥ 90% |
| **PC-AXIS** | Bede blocks against the **published** Voynich references (h2 = 2.6139 from `results119` `voynich_eval_target`; slot balance = 0.930 from `results152`), with s_v = 0 | \|z\| > 3 on both h2 and slot balance |
| **PC-CODESWITCH** (K16) | see Arm 2 | power ≥ 0.80, p_holm < 0.01 |
| **NC-K16-SHUF** | see Arm 2 | FPR ≤ 0.05 |

Arm 1 is gated by PC-VOLPIANO-REPEAT, NC-SHUF-TOKEN, NC-SHUF-MELODY, PC-LAG2, NC-LAG2, PC-KNOWN-FAR, NC-FALSE-CLOSE, PC-D-CLOSE and PC-AXIS. The K15 leg of Arm 2 is gated by PC-KNOWN-FAR, NC-FALSE-CLOSE and PC-D-CLOSE. The K16 leg of Arm 2 is gated by PC-CODESWITCH and NC-K16-SHUF. If a leg's gate fails, that leg reports `INSTRUMENT_BLIND` and its Voynich numbers are printed without interpretation.

## Arm 1: chant and Volpiano (#87)

Representations R = {`VOLP_SYL`, `VOLP_WORD`, `CHANT_TEXT_OCC`, `CHANT_TEXT_TYPE`}. **Core axes** (the proposal's four): slot balance, h2, C10+ (axis metric `wo_res1`; `wo_res2` reported), and R156 lag-2 (`z_lag2`). The repetition axis is the M3b ratio. Holm families: the 16 divergence tests (4 R × 4 axes) form one family, and the 4 one-sided D > 6.0 tests form another.

- **`CHANT_MUSIC_FALSIFIED`**: the Arm 1 controls pass, **and** for **every** representation in R, mean D > 6.0 (p_holm < 0.01) **and** the representation is divergent on ≥ 2 of the 4 core axes.
- **`CHANT_MUSIC_COMPATIBLE`**: the Arm 1 controls pass, **and** at least one representation has mean D < 5.5 **and** matches Voynich (|z| ≤ 3) on the repetition axis, on slot balance and on h2.
- **`CHANT_MUSIC_UNRESOLVED`**: the controls pass and neither of the above holds.
- **`INSTRUMENT_BLIND`**: an Arm 1 gating control fails.

## Arm 2: period languages and real code-switching (K15 / K16)

**K15 leg (R107_v2 D, the round-119 scale on which K15 was extended).** Corpora: `MHG_REM`, `OLDCZECH_LE1438`, `OLDSPANISH_LE1450`, `ME_LETTERS_MONO_LE1500`, `PCEEC2_CS_LE1500`. Two one-sided tests per corpus, each Holm-corrected over the 5 corpora: mean D > 6.5 ("separated"), and mean D < 5.5 ("closes").

**K16 leg (round-13 detector, `scripts13/hybrid/hmm.py`, `null_stat`).** A block is a set of whole letters (or Voynich pages), drawn by seeded sampling without replacement inside the block until it reaches the target size. Each letter or page is one HMM chain. Per block: **stick_ex** = `self_minus_stationary` minus its mean over 30 within-page (within-letter) shuffles, and **drun_ex** = `d_run_k2` minus its null mean.
- Tier **ANY**: blocks of ≥ 3,000 tokens from `PCEEC2_CS_LE1500` letters. The foreign-token share across those letters is 1.5%; this was measured from the corpus before lock and is not a Voynich number.
- Tier **DENSE**: blocks of ≥ 2,000 tokens from the 30 PCEEC2 letters (≤ 1500) whose foreign-token share is ≥ 0.03.
- **MONO** blocks of matched size from `ME_LETTERS_MONO_LE1500`; 30 per tier.
- **PC-CODESWITCH**: for each (tier, metric), power = the share of the 30 CS blocks above the 95th percentile of the matched MONO blocks, plus a one-sided Mann-Whitney test (CS > MONO). Holm over the 4 (tier, metric) cells. The gate passes if some cell has power ≥ 0.80 and p_holm < 0.01. The cells that pass are the *certified cells*.
- **NC-K16-SHUF**: per tier, 30 CS blocks with words shuffled within each letter (a fresh seed per block), scored the same way. FPR = the share above MONO's 95th percentile, which must be ≤ 0.05 in every certified cell.
- **Voynich**: 30 blocks per tier, whole pages of `voynich_running` (10b), same sizes. The K16 leg *replicates* if, in every certified cell, Voynich blocks are lower than CS blocks (one-sided Mann-Whitney, p_holm < 0.01 over the certified cells).

**Nahuatl leg: DEFERRED** (data gate above).

Verdicts:
- **`K15_K16_REOPENED`**: any of the 5 corpora closes (mean D < 5.5, p_holm < 0.01).
- **`K15_K16_CERTIFIED`**: all 5 are separated, the K16 leg replicates, **and** the Nahuatl control is valid. *This cannot be reached this round because the Nahuatl leg is DEFERRED.*
- **`K15_K16_HOLD_NAHUATL_DEFERRED`**: all 5 are separated and the K16 leg replicates.
- **`K15_HOLD_K16_BLIND`**: all 5 are separated, and PC-CODESWITCH or NC-K16-SHUF fails.
- **`K15_K16_PARTIAL`**: anything else (for example, some corpus neither separated nor closing, or K16 certified but not replicated).
- **`INSTRUMENT_BLIND`**: a K15 gating control fails.

## What the results would and would not mean

- `CHANT_MUSIC_FALSIFIED` rules out, narrowly, that the Voynich text behaves like **pre-1450 chant as catalogued in CantusCorpus**, either as Volpiano pitch strings tokenised at syllable or word level or as liturgical chant texts. It does not rule out other notations (neumes as shapes were tested in round 146), other tokenisations of melody (intervals, neume groups), polyphony, secular song, or music under a further encoding.
- Arm 2 replaces the post-1500 Bible proxies with pre-1450 or 15th-century corpora on the round-119 D scale. It is not a composition claim. The K16 leg can only see switching at the density real 15th-century letters show. Dense macaronic sermons or accounts are untested because no tagged corpus was obtainable.
- Nothing here assigns any meaning to Voynich glyphs.

## Files

- `scripts163/1630_fetch_period_corpora.py`: fetch (raw data git-ignored; rebuild command in `.gitignore`).
- `scripts163/common163.py`: corpus builders.
- `scripts163/1631_proposal_v.py`: writes `results163/controls_163.json` first, then (only if the gates pass) `results163/eval_163.json`.
- Report: `scripts163/REPORT163_PROPOSAL_V_CHANT_VOLPIANO_PERIOD_LANGUAGES.md`.
- Any instrument fix found in controls-only smoke tests goes into `PREREG163_ADDENDUM_A.md`, merged before any Voynich evaluation.
