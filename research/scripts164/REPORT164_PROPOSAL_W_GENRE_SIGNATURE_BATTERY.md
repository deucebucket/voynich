> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 164 Report: Proposal W. Pre-1450 genre-signature benchmark battery (instruction #112, travel #115, women's medicine #173; diary #114 / #118 / #119 deferred)

**Preregistration:** `scripts164/PREREG164_PROPOSAL_W_GENRE_SIGNATURE_BATTERY.md` (PR #600) and `PREREG164_ADDENDUM_A.md` (PR #601). Both were merged before any Voynich number of this round was computed. **No Voynich number was computed in this round.** The evaluation script refused to run because a gating control failed.
**Source:** Gemini's Proposal W (Wave 5i), [removed] lines 144-159. Background: deep-research findings folder ([removed]) (`DR-11_12`, `DR-13_14`, `Prompt25`, `Prompt10`).
**Scripts:** `1640_fetch_genre_corpora.py` (fetch), `common164.py` (corpus builders), `1641_proposal_w.py` (`controls` → `results164/controls_164.json`; `eval` → `results164/eval_164.json`, which here holds only the refusal record), `1642_addendum_a_within_language.py` (→ `results164/addendum_a_within_language.json`). Block-level rows: `results164/sblocks_164.json` (genre-signature S-blocks) and `results164/r107_blocks_164.json` (R107_v2 blocks of the texts; no Voynich comparison).

No meanings are assigned. Words are symbols that get counted, and every result is a number set against controls.

Owner hypotheses. #112: [project hypothesis, see Research Questions in the ledger] #115: [project hypothesis, see Research Questions in the ledger] #118: [project hypothesis, see Research Questions in the ledger] #119: [project hypothesis, see Research Questions in the ledger] #173: [project hypothesis, see Research Questions in the ledger] (#114 has no owner quote.)

## Verdict

| Genre | Preregistered verdict | Addendum A verdict |
|---|---|---|
| INSTRUCTION (#112) | **INSTRUMENT_BLIND** | **INSTRUMENT_BLIND** |
| TRAVEL (#115) | **INSTRUMENT_BLIND** | **INSTRUMENT_BLIND** |
| WOMENS_MED (#173; single text) | **INSTRUMENT_BLIND** | **INSTRUMENT_BLIND** |
| DIARY / RICORDANZE (#114 / #118 / #119) | **DEFERRED** (data gate) | DEFERRED |
| **Overall** | **INSTRUMENT_BLIND** | **INSTRUMENT_BLIND** |

The battery cannot tell these pre-1450 genres apart from one another, so it cannot say whether Voynich resembles any of them. Every other control passed. What the round does establish is about the instrument and the corpora, and is useful for the next attempt:

1. **Across languages, "genre" in these texts is mostly language and text identity.** Pooled 4-class CV accuracy is 0.667, and 0.567 among the 3 genres (gate 0.80). In leave-one-text-out, a held-out text is almost never assigned to its own genre: Mandeville goes to INSTRUCTION in 36/37 blocks, Milione in 18/19, Forme of Cury to TRAVEL in 7/7.
2. **Within one language the result is mixed.** English instruction vs English travel separates at 0.853 (p_holm 0.003), but only on vocabulary-level features. On the language-agnostic signature features (entry length, formulaic openers, entry-to-entry drift) it is 0.50, chance. Italian Cennini vs Italian Milione is 0.633 (p_holm 0.154), which fails. The one same-language genre contrast that clearly passes is Latin Hildegard vs Latin Bede/Caesar (0.967 FULL, 0.817 STRUCT).
3. **The signature detectors themselves work.** Planted formulaic openers and planted entry-to-entry drift are detected at power 1.00, token- and chapter-shuffled nulls give FPR 0.00, and the Forme of Cury shows a strong opener signature in every block (`open_rep` 0.94, `open_z` ≥ 3 in 7/7).

## External data

| Used | Source / licence | Built |
|---|---|---|
| Forme of Cury (c. 1390) + 1381 *Ancient Cookery* (Pegge 1780) | Project Gutenberg #8102 via the PG mirror `gutenberg.pglaf.org` (`www.gutenberg.org` answered HTTP 503 to scripts); PG licence | 277 recipes, 16,350 tokens (headings and footnotes removed) |
| Master of Game (1406-13), Baillie-Grohman 1909 (modernised) | PG #43452; PG licence | 88 paragraphs, 43,806 tokens |
| Cennini, *Il libro dell'arte* (Milanesi 1859) | it.wikisource scan-page wikitext (API); PD text, CC BY-SA 4.0 | 189 chapters, 33,560 tokens |
| Mandeville's Travels, Cotton, modern spelling (Macmillan 1900) | PG #782; PG licence | 604 paragraphs, 79,550 tokens |
| Marco Polo, *Il Milione*, Tuscan, ed. Olivieri (Laterza 1912) | it.wikisource (Addendum A1: only 30 chapters of the Pagani 1827 Crusca text are transcribed); PD text, CC BY-SA 4.0 | 184 chapters, 51,044 tokens |
| Hildegard, *Causae et curae*, Kaiser (Teubner 1903) | Internet Archive OCR `hildegardiscaus00hildgoog`; PD edition | 591 paragraphs, 75,112 tokens (rubrics, running heads and line numbers removed) |
| Generic prose: Bede, Caesar | `data10` (10b), natural paragraphs | 274 / 273 paragraphs, 34,873 tokens each |

All raw data was fetched on 2026-11-26. It is git-ignored under `data164/raw/`, and `.gitignore` carries the rebuild command.

**Deferred, each with a data gate (see the prereg):**
- **Diary / ricordanze, the whole genre.** Biblioteca Italiana bibit001396 / bibit000785 is a JavaScript app with licence "Unknown" serving in-copyright modern editions. The Internet Archive OCR of Velluti 1914 and Pitti 1905 interleaves editorial footnotes and loses entry boundaries. *Gate:* at least 30,000 tokens of entry-segmented pre-1450 ricordanze under a usable licence.
- **Trotula.** The ancientlibrary.net text is Green's in-copyright edition.
- **Curious Cures.** There is no bulk export and the CUDL terms bar systematic extraction.
- **digilibLT Caelius / Soranus.** About 16 KB, too small.
- **MarVels Marco Polo.** No bulk endpoint was found.

## 1. Controls (all computed before any Voynich value)

| Control | Gate | Result |
|---|---|---|
| **PC-GENRE-SEPARATION** (FULL features, 30 S-blocks per class, 5-fold CV, 1,000 permutations, Holm over 5) | acc ≥ 0.80 and p_holm < 0.01 for every test | **FAIL.** T_ALL 0.667 (p_holm 0.005). **T_GENRES 0.567** (0.005). INSTRUCTION vs GENERIC 1.000, TRAVEL vs GENERIC 1.000, WOMENS_MED vs GENERIC 0.950 (each 0.005) |
| NC-TOKSHUF (30 seeds per class; `open_z` ≥ 3) | FPR ≤ 0.05 | **PASS.** 0.00 in all 4 classes (mean z −0.20 to +0.18) |
| NC-CHAPSHUF (30 seeds per class; `drift_z` ≥ 3) | FPR ≤ 0.05 | **PASS.** 0.00 in all 4 (mean z −0.13 to +0.05) |
| PC-PLANT-OPEN (30 GENERIC blocks, planted opener p = 0.4) | power ≥ 0.80 | **PASS.** 1.00 (mean z 7.20) |
| PC-PLANT-DRIFT (30 chapter-shuffled GENERIC blocks, 30% carry-over) | power ≥ 0.80 | **PASS.** 1.00 (mean z 9.80) |
| PC-KNOWN-FAR (Bede, Dante, 30 R107 blocks each, published target) | D > 6.5 in ≥ 90% | **PASS.** Bede 7.88 ± 0.10, Dante 7.81 ± 0.09, 100% |
| NC-FALSE-CLOSE | D < 5.5 in ≤ 5% | **PASS.** 0% |
| PC-D-CLOSE (inherited from round 163) | D < 5.5 in ≥ 90% | **PASS.** Mean D 1.006, 30/30 |
| PC-AXIS (Bede vs published h2 / slot balance) | \|z\| > 3 on both | **PASS.** z_h2 +317.7, z_slot −8.69 |

PC-GENRE-SEPARATION confusion (T_GENRES): INSTRUCTION → INSTRUCTION 11, → TRAVEL 18. TRAVEL → INSTRUCTION 19, → TRAVEL 11. WOMENS_MED → WOMENS_MED 29. The one genre that separates, WOMENS_MED, is also the only Latin one among the three.

**Addendum A2, within-language gate (`addendum_a_within_language.json`; written and merged after the failure above, before any Voynich value):**

| Test | n per class | FULL acc | p_holm | STRUCT-only acc (p) | Gate |
|---|---|---|---|---|---|
| WL_EN: Forme of Cury + Master of Game vs Mandeville | 17 / 17 | 0.853 | 0.003 | 0.500 (0.60) | pass |
| **WL_IT: Cennini vs Milione** | 15 / 15 | **0.633** | **0.154** | 0.533 (0.51) | **FAIL** |
| WL_LA: Hildegard vs Bede/Caesar | 30 / 30 | 0.967 | 0.003 | 0.817 (0.001) | pass |

The addendum gate fails as well, so `eval` refused under both the preregistered and the addendum gate (`eval_164.json`: `status: REFUSED_GATES_FAILED`, `voynich_evaluated: false`).

**Reported diagnostics (not gating).**
- STRUCT-only separation (entry length, opener, drift): T_ALL 0.492, T_GENRES 0.444 (p_holm 0.052), INSTRUCTION / TRAVEL / WOMENS_MED vs GENERIC 0.767 / 0.883 / 0.833.
- Leave-one-text-out, own-genre share (FULL): Forme of Cury 0.00, Master of Game 0.10, Cennini 0.20, Mandeville 0.00, Milione 0.05. STRUCT: 0.00 / 0.10 / 0.27 / 0.00 / 0.05.
- Signature presence on real text, as the share of S-blocks with `open_z` ≥ 3 / with `drift_z` ≥ 3, and the mean `open_rep` and `drift_ratio`:

| Text | S-blocks | open_z ≥ 3 | drift_z ≥ 3 | open_rep | drift_ratio | mean entry (log2) |
|---|---|---|---|---|---|---|
| FORME_OF_CURY | 7 | 1.00 | 1.00 | 0.936 | 1.213 | 5.72 |
| MASTER_OF_GAME | 10 | 0.60 | 0.00 | 0.557 | 1.119 | 8.19 |
| CENNINI | 15 | 0.40 | 0.27 | 0.423 | 1.230 | 7.16 |
| MANDEVILLE | 37 | 0.86 | 0.38 | 0.748 | 1.171 | 6.76 |
| MILIONE | 19 | 0.26 | 0.37 | 0.390 | 1.226 | 7.66 |
| HILDEGARD_CC | 35 | 0.26 | 0.29 | 0.327 | 1.195 | 6.61 |
| latin_bede | 16 | 0.44 | 0.13 | 0.201 | 1.138 | 6.67 |
| latin_caesar | 16 | 0.50 | 0.13 | 0.266 | 1.124 | 6.93 |

The opener signature is strongest in the recipe text, where 94% of entries open with a recurring word (*take / tak / nym*). It is also strong in Mandeville, where 47% of paragraphs open with *and*. That second case is a property of the language, not the genre, and it is why opener concentration does not separate instruction from travel.

## 2. Voynich

Not evaluated. The R107_v2 blocks of the six texts were computed (`r107_blocks_164.json`, 30 per text) and are kept for a future, properly gated round. They were **not** compared with Voynich here.

## What this does and does not show

- It does **not** show that Voynich is or is not like an instruction book, a travel narrative or a women's-medicine treatise. No such comparison was made.
- It does show that a genre-signature test built on these features (entry length, formulaic-opener concentration, entry-to-entry lexical drift, h2 / word length / TTR) cannot separate pre-1450 instruction prose from travel prose once more than one language is involved. Within English it separates them only on vocabulary statistics. Proposal W's premise that "the four genre families must be measurably distinguishable" does not hold on these corpora, so its falsification verdict cannot be reached with them.
- Any future Voynich-vs-genre comparison of the kind Proposal W asks for needs, at minimum, same-language corpora per genre with ≥ 30 S-blocks each, and genre features that survive leave-one-text-out. Otherwise "genre" is text identity.

## Limits

- One text for WOMENS_MED, and it is general medicine (*Causae et curae*), not an obstetric casebook. It is OCR, and its separation from GENERIC may partly reflect OCR noise and medical vocabulary.
- Master of Game and Mandeville are modernised-spelling editions. The Milione is the Laterza 1912 edition (Addendum A1), and its prologue is in a northern spelling.
- The EN and IT within-language tests have 15 to 17 blocks per class, below the proposal's 30. That is all the text available.
- PC-D-CLOSE was inherited from round 163 (the same instrument), not recomputed.
- The diary genre and all women's-medicine sources other than Hildegard are deferred.
- Picture-side predictions of #118 / #119 / #173 are not addressed.

## Addenda (disclosed)

- **A1** (before any control was run): Wikisource rate limits and transcluded pages meant the fetch was rewritten to read scan-page wikitext in batches. Milione was switched from Pagani 1827 (30 chapters on Wikisource) to Laterza 1912 (complete).
- **A2** (after the controls-only run, before any Voynich value): a within-language separation gate, reported alongside. It also failed (WL_IT). The preregistered verdict, INSTRUMENT_BLIND, stands, and the addendum verdict is the same.
- After A2 was merged, `1641_proposal_w.py eval` was changed only to write the refusal record to `eval_164.json`. No test or threshold was changed.
