> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration: Round 164, Proposal W (Wave 5i)

**Pre-1450 genre-signature benchmark battery: instruction / how-to manuals (#112), Florentine ricordanze diaries (#114 / #118 / #119), chaptered travel narratives (#115), women's medicine (#173)**

Locked 2026-11-26, before any Voynich number for this round was computed. Source: Gemini's Proposal W in the Wave-5 proposals ([removed], lines 144-159). Background: deep-research findings folder ([removed]) `DR-11_12_womens_medicine_instruction_diary.md`, `DR-13_14_illustrated_herbal_travel_cycles.md`, `Prompt25_curious_cures_consilia.md` (Curious Cures access), `Prompt10_workshop_workflows.md` (read; codicology only, no corpus for this round).

No decipherment, no meanings. Words are symbols that get counted. Every result is a number set against controls.

Owner hypotheses (from the project issues):
- #112 (the project owner): [project hypothesis, see Research Questions in the ledger]
- #114 (first-person diary): no owner quote in the issue.
- #115 (the project owner): [project hypothesis, see Research Questions in the ledger]
- #118 (the project owner): [project hypothesis, see Research Questions in the ledger]
- #119 (the project owner): [project hypothesis, see Research Questions in the ledger]
- #173 (the project owner): [project hypothesis, see Research Questions in the ledger]

What this round can and cannot touch: it tests only the *text-statistical* side of these contenders (does plain text of that genre look like Voynich?). The picture-side predictions of #118 / #119 / #173 (composite plants, part counts, face tags, label recurrence) are not tested here.

## Data (fetched by `scripts164/1640_fetch_genre_corpora.py`, 2026-11-26; raw files git-ignored under `data164/raw/`)

| Genre | Text (key) | Resource | Licence as stated |
|---|---|---|---|
| INSTRUCTION (#112) | `FORME_OF_CURY` | Forme of Cury (c. 1390) + the 1381 "Ancient Cookery" recipes, Pegge 1780, Project Gutenberg #8102 (PG mirror `gutenberg.pglaf.org`; `www.gutenberg.org` answered HTTP 503 to scripts) | PG licence |
| INSTRUCTION | `MASTER_OF_GAME` | Master of Game (1406-13), Baillie-Grohman 1909 (modernised spelling), PG #43452 | PG licence |
| INSTRUCTION | `CENNINI` | Cennini, *Il libro dell'arte* (c. 1390s), Milanesi 1859, it.wikisource chapter pages (MediaWiki API) | PD text; Wikisource CC BY-SA 4.0 |
| TRAVEL (#115) | `MANDEVILLE` | Mandeville's Travels, Cotton version, modern spelling (Macmillan 1900), PG #782 | PG licence |
| TRAVEL | `MILIONE` | Marco Polo, *Il Milione*, Testo della Crusca (14th-c. Tuscan; Pagani 1827), it.wikisource chapter pages | PD text; Wikisource CC BY-SA 4.0 |
| WOMENS_MED (#173) | `HILDEGARD_CC` | Hildegard of Bingen, *Causae et curae*, Kaiser (Teubner 1903), Internet Archive OCR `hildegardiscaus00hildgoog` | PD edition |
| GENERIC prose | `latin_bede`, `latin_caesar` | `data10` (round 10b), natural segmentation | as round 10 |

**DEFERRED, each with a data gate:**
- **DIARY / RICORDANZE (#114 / #118 / #119): the whole genre is DEFERRED.** Biblioteca Italiana (bibit001396 Branca *Mercanti scrittori* with Pitti, Velluti, Morelli; bibit000785 Datini letters) is a JavaScript application with no static text route found, its licence is recorded as "Unknown" (DR-11_12 §B), and the editions are modern and in copyright. The only free machine-readable routes found are Internet Archive OCR of Velluti 1914 (`lacronicadomesti00velluoft`) and Pitti 1905 (`cronicadibuonacc00pittuoft`). In both, editorial footnotes are interleaved with the text, and entry boundaries are lost at page breaks; checked 2026-11-26. A diary signature built from them would mostly measure the editors' apparatus. *Gate:* at least 30,000 tokens of pre-1450 ricordanze text with recoverable entry boundaries and no editorial apparatus, under a licence that permits statistical use.
- **Trotula** (ancientlibrary.net). The text is Monica Green's in-copyright critical edition (via Mirabile). *Gate:* a licensed or public-domain Latin Trotula text of at least 20,000 tokens.
- **Curious Cures (CUDL).** No bulk export exists, the transcription licence is not stated, and the CUDL terms forbid systematic extraction (Prompt25). *Gate:* a bulk export under a stated licence.
- **digilibLT Caelius / Soranus gynaecia** (about 16 KB, CC BY-NC-SA 3.0). It is below the size needed for one block. *Gate:* at least 20,000 tokens.
- **MarVels (Ca' Foscari) Marco Polo editions.** No bulk text endpoint was located. The Tuscan *Milione* from Wikisource stands in.

Disclosed limits of what was used: `MASTER_OF_GAME` and `MANDEVILLE` are modernised-spelling editions. `HILDEGARD_CC` is a general medical work (its book II holds much of the women's material) and not an obstetric casebook; it is OCR. So the WOMENS_MED family is one text, and its verdict is labelled *single-text*. Genres and languages are confounded (INSTRUCTION is English + Italian, TRAVEL is English + Italian, WOMENS_MED and GENERIC are Latin). The secondary diagnostics below measure how much of the separation is language.

## Corpora built (`scripts164/common164.py`; cached in git-ignored `data164/corpora/`)

Each text becomes an ordered list of **entries**, the genre's natural unit: a recipe (Forme of Cury), a paragraph (Master of Game, Mandeville, Hildegard, Bede, Caesar), or a chapter (Cennini and Milione, where the chapter is one procedure or one place). Titles, rubrics and headings are removed everywhere, so an entry is body text only. Footnotes, line numbers and running heads are also removed. The builder docstrings give the exact rules. Words are lowercased letter strings (Latin j→i, v→u for Hildegard). **Voynich entries** are the paragraphs (`par`) of `voynich_running` (10b) in folio order, with EVA glyph units.

## Instrument A: genre-signature blocks (S-blocks)

An **S-block** is a run of whole consecutive entries. It closes once it has at least 2,000 tokens *and* at least 8 entries. Each text is cut into non-overlapping S-blocks in canonical order, and a final incomplete block is dropped. Per S-block:
- **ELEN.** `elen_logmean` is the mean log2 entry length. `elen_cv` is the coefficient of variation of entry lengths.
- **OPEN (formulaic-opener concentration).** `open_rep` is the share of entries whose first word is also the first word of at least one other entry in the block. Null: all tokens of the block are shuffled with the entry lengths kept, 30 seeds. This gives `open_null` mean and sd, `open_z` and `open_ratio`.
- **DRIFT (entry-to-entry lexical drift).** `drift_ratio` is the mean Jaccard of word-type sets of adjacent entries divided by the mean Jaccard over all entry pairs in the block. Null: entry order permuted within the block, 30 seeds, giving `drift_z`.
- **Text metrics (the R107_v2 text axes available at S-block size):** `h2` (lib10 `H2`, unit bigram conditional entropy), `wl` (mean word length) and `ttr` (types / tokens on the first 2,000 tokens).

**Classes for separation:** INSTRUCTION, TRAVEL, WOMENS_MED and GENERIC. Each class takes **30 S-blocks**, sampled without replacement from the union of its texts' S-blocks. Allocation is round-robin across texts in a seeded random order (seed 164000 + class index). If a class has fewer than 30 S-blocks, all of them are used and the count is reported.

## Instrument B: R107_v2 blocks on the Voynich EVAL skeleton (as rounds 119 / 152 / 163)

The round-119 canonical equal-token bifolium split is used (seed 11901; EVAL = 17,489 running tokens; `sd_half` from `results119`). Each text in {`FORME_OF_CURY`, `MASTER_OF_GAME`, `CENNINI`, `MANDEVILLE`, `MILIONE`, `HILDEGARD_CC`} plus the references `latin_bede` and `italian_dante` (from `lib107.bede_words`) gets **30 blocks** (seed 164100 + 100·text index + b). A block is the contiguous 17,489-word run starting at a uniform random offset, cyclic when the text is shorter, laid on the EVAL skeleton with `lib107.lay_text`. Per block: `lib107.battery` → `R119.eval_against_target` → **D**, and the axes h2, F1 and wo_res1. **Slot balance** is computed with the round-163 function (`144_controls.eval_positional_semantics`, n_perm = 100, round-148 rule). Instruments are imported from `scripts163/1631_proposal_v.py`, not reimplemented.

**Voynich references (only in `eval`, after the controls pass).** The EVAL battery is computed and checked against the published round-119 target. Voynich slot balance is computed on EVAL. Voynich sds are `sd_half` for h2 and F1, and for slot balance the published round-163 sd over 30 bifolium splits (`results163/eval_163.json`, `voynich_sd.slot_balance`), which is not recomputed. The Voynich S-block axes come from all non-overlapping Voynich S-blocks (same rule), with mean and sd over blocks.

**Axis comparison** is as in round 163: z = (m_c − m_v) / sqrt(s_c² + s_v²), with a two-sided normal p. *Divergent* means |z| > 3 and p_holm < 0.01. *Matches* means |z| ≤ 3. For the S-axes, a text's mean and sd are over all its non-overlapping S-blocks.

**D tests** are one-sided on the 30 block Ds: t = (mean D − threshold) / (sd / √30), normal p.

## Controls (all written to `results164/controls_164.json` before any Voynich value; the script refuses to evaluate Voynich if a gate fails)

| Control | Definition | Gate |
|---|---|---|
| **PC-GENRE-SEPARATION** | Nearest-centroid classifier on z-standardised FULL features (the 9 S-block features above), with standardisation fitted on the training folds only. Stratified 5-fold CV (seed 164500). Five tests: **T_ALL** (4 classes), **T_GENRES** (the 3 genre classes only), and **T_g vs GENERIC** for each genre g (3 binary tests). Each p comes from 1,000 label permutations (p = (1 + #perm acc ≥ real) / 1001), Holm over the 5 | every test: CV accuracy ≥ 0.80 **and** p_holm < 0.01 |
| **NC-TOKSHUF** | Per genre class (GENERIC included), 30 seeds (texts taken round-robin). The text's tokens are shuffled globally and re-poured into the original entry lengths, then cut into S-blocks, and one random S-block is scored | FPR (`open_z` ≥ 3) ≤ 0.05 per class |
| **NC-CHAPSHUF** | The same, but the entries of the text are permuted globally (chapter shuffle) | FPR (`drift_z` ≥ 3) ≤ 0.05 per class |
| **PC-PLANT-OPEN** | 30 GENERIC S-blocks; each entry's first word is replaced by the planted token `xa` with probability 0.4 (seeded) | power (`open_z` ≥ 3) ≥ 0.80 |
| **PC-PLANT-DRIFT** | 30 GENERIC S-blocks cut from a chapter-shuffled text (natural drift removed). In each entry i > 0, 30% of positions (at least 3) get tokens drawn from entry i − 1 | power (`drift_z` ≥ 3) ≥ 0.80 |
| **PC-KNOWN-FAR** | 30 blocks each of `latin_bede` and `italian_dante` against the published EVAL target | D > 6.5 in ≥ 90% of each |
| **NC-FALSE-CLOSE** | the same blocks | D < 5.5 in ≤ 5% |
| **PC-D-CLOSE** | inherited, not recomputed: round 163 `controls_163.json` (the same instrument, 30 Voynich bifolium splits, mean D 1.006, 30/30 < 5.5) | already passed |
| **PC-AXIS** | Bede blocks against the published Voynich h2 (2.6139) and slot balance (0.930), with s_v = 0 | \|z\| > 3 on both |

**Reported, not gating** (preregistered diagnostics of the language confound and of signature presence):
- STRUCT-only separation: the same five tests on the 6 language-agnostic features (ELEN, OPEN, DRIFT only).
- Leave-one-text-out: for INSTRUCTION and TRAVEL (the genres with ≥ 2 texts in 2 languages), train on all other texts' blocks and report the share of the held-out text's blocks assigned to its own genre, for FULL and STRUCT features.
- Signature presence on real text: per text, the share of S-blocks with `open_z` ≥ 3 and with `drift_z` ≥ 3.

## Verdicts (per genre; DIARY is DEFERRED)

Holm families: the 6 one-sided "D > 6.5" tests; the 6 "D < 5.5" tests; and the 18 R107 axis tests (6 texts × {slot balance, h2, F1}).

For a text *t*:
- **matches(t):** mean D < 5.5 with p_holm < 0.01, **or** |z| ≤ 3 on all three signature axes: `drift_ratio`, `open_rep` and slot balance.
- **falsified(t):** mean D > 6.5 with p_holm < 0.01, **and** slot balance is divergent, **and** h2 or F1 is divergent.

For a genre:
- **`GENRE_STRUCTURAL_MATCH`:** the gates pass and some text of the genre matches.
- **`GENRE_PROSE_FALSIFIED`:** the gates pass, no text matches, and every text of the genre is falsified.
- **`GENRE_UNRESOLVED`:** the gates pass and neither of the above holds.
- **`INSTRUMENT_BLIND`:** a gate fails. The script then refuses to evaluate Voynich.

**Overall:** `GENRE_PROSE_FALSIFIED_3_OF_4_DIARY_DEFERRED` if all three tested genres are falsified; `GENRE_STRUCTURAL_MATCH` if any genre matches; otherwise `GENRE_MIXED`. The proposal's full `GENRE_PROSE_FALSIFIED` (all four genres) cannot be reached this round. WOMENS_MED is a single-text verdict.

## What the results would and would not mean

A falsified genre says, narrowly, that the plain text of *these* pre-1450 texts, cut on the Voynich EVAL skeleton, does not produce Voynich's R107_v2 profile and slot balance. It does not rule out an encoded or faceted transformation of such content (Proposals P / S), other texts of the genre, or the picture-side predictions of #118 / #119 / #173. A match would only mean "not distinguishable on these axes". Nothing here assigns meaning to any Voynich glyph.

## Files

- `scripts164/1640_fetch_genre_corpora.py`: fetch (raw data git-ignored; rebuild command in `.gitignore`).
- `scripts164/common164.py`: corpus builders.
- `scripts164/1641_proposal_w.py`: `controls` → `results164/controls_164.json`, then `eval` (refuses if the gates fail) → `results164/eval_164.json`.
- Report: `scripts164/REPORT164_PROPOSAL_W_GENRE_SIGNATURE_BATTERY.md`.
- Any instrument fix found in controls-only smoke tests goes into `PREREG164_ADDENDUM_A.md`, merged before any Voynich evaluation.
