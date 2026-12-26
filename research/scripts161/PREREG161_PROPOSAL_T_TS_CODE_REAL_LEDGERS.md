> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration: Round 161, Proposal T (Wave 5f)

**The published Timm & Schinner generator on the held-out battery, and real line-faithful inventories (DALME) and the DBNL *Antidotarium Nicolai* as controls**

Locked 2026-11-26 before any Voynich number of this round was computed, and before any metric was computed on the fetched control texts or on Timm & Schinner output. The source is Gemini's Proposal T (Wave 5f), [removed] lines 86–104 and 124, which cites deep-research notes DR-02, DR-03 and DR-04 (deep-research findings folder, [removed]; DR-03 = `DR-03_rugg_table_grille_timm_schinner.md`, DR-04 = `DR-04_line_bounded_ledgers_inventories.md`, DR-02 = `DR-02_real_faceted_technical_lexicon.md`, plus `Prompt19_dalme_bulk_nal1351.md`).

This round makes no decipherment claims and assigns no meanings. Results are numbers against controls. "Recipe", "inventory" and "slot" name data sources and instrument parts, not readings of the Voynich text.

## Question (from the proposal)

1. How does the exact published, MIT-licensed Timm & Schinner self-citation generator (github.com/TorstenTimm/SelfCitationTextgenerator, Zenodo 10.5281/zenodo.2531632) score on the held-out R107_v2 26-metric battery, R144/R148 slot balance, the line-1 `{p, f}` tier (R135/R149/R158), the R121 leaf turn and the R156 lag-2 `qo-` rhythm, replacing the earlier verbal approximation?
2. Do real line-faithful medieval inventories (DALME Florentine Wards MPAP 4 via FromThePage "Verbatim Plaintext", and DALME Historical Pharmacopeias) reproduce Voynich's line-bounded coupling (C1, cpl about 1.20, C10+)? And what is the DBNL *Antidotarium Nicolai* compound-recipe baseline on the slot metrics?

## Data (fetched by `scripts161/1610_fetch_controls.py`; raw files git-ignored in `data161/raw/`, sha256 in `data161/raw/manifest_161.json`)

| Arm | Source | Access / licence | Status at lock |
|---|---|---|---|
| 1 | Timm & Schinner repo, pinned commit `a6ede22` (2019-11-29), shipped `executable/text-generator.jar` | GitHub, MIT | Fetched. Shipped jar with shipped `conf.properties` (seed 19) reproduces the shipped `generate/generated_text.txt` **byte for byte** (checked before lock). |
| 2a | FLOR: FromThePage collection "Firenze_Magistrato dei pupilli avanti il Principato 4" (Fordham, DALME orbit), per-work Verbatim Plaintext | Public export; no licence stated; derived statistics only | Fetched (manifest 25000142, a 1907 printed book, excluded by rule). |
| 2a | HP: the 13 DALME Historical Pharmacopeias records dated before 1450 (Prompt19 table), folio transcriptions from `data.dalme.org/transcriptions/<id>/` | ODC-By 1.0 (DALME Open Access page) | Fetched (counts in the report). |
| 2b | DBNL *Antidotarium Nicolai*, van den Berg 1917 (1471 Latin princeps + Middle Dutch), TEI XML | DBNL terms ("mogelijk auteursrechtelijk beschermd"); derived statistics only | Fetched. |
| — | Rugg table-and-grille | — | **UNIMPLEMENTABLE_WITHOUT_INVENTION** (DR-03: no syllable inventory, table or grille-movement algorithm published). Logged, not run. |
| — | OVI Datini letters / Tripodi 2019 Morelli *Ricordi* (proposal's NC-PROSE examples) | not machine-fetchable as a clean corpus by a small script (OVI is a query interface; Tripodi is a PDF) | Substituted by the repo's certified reflowed-prose controls `latin_bede` and `italian_prose` (`data10/`). |

## Shared Voynich infrastructure (imported, not reimplemented)

- R119 equal-token stratified bifolium split, seed 11901 (FIT 17,581 / EVAL 17,489 running tokens), R119 `sd_half`, `R119.eval_against_target`.
- R107_v2 battery `L107.battery` (14 constraints, 26 metrics), `L107.zvec/dist/constraints_met`.
- R150 `eval_r121_leaf_turn` and `eval_r144_r145_r148` (slot balance).
- R156 `s4_counts` (lag profile of a marker indicator) and `prefix_of`.
- R104 `closure_ratio` (C1), R83 `line_metrics` (cpl), and the battery's own `wo_res1/wo_res2` construction (C10+), called through the same library functions.

## Arm 1: the published Timm & Schinner code

**Execution.** `java -cp <rundir>:scripts161:text-generator.jar TSHarness out.tsv`. `TSHarness.java` calls the generator's public constructor (which runs and saves exactly as `java -jar` does), then reads `generatedText`, `lineArrays` and `paragraphInitialLineArrays` by reflection to recover paragraph-initial flags. It draws no random numbers; the script asserts that the harness text equals the generator's own saved file for every seed.

**Configuration.** Shipped `conf.properties`, unchanged except:
- `method.random.pseudo.seed` = 1611 … 1640 (30 seeds);
- `text.lines_to_create` = **1937** (= 17,489 EVAL tokens / 9.027 tokens per line of the shipped seed-19 run, so corpus size matches `voynich_EVAL`);
- `save.path` (output location only).

The shipped seed-19, 1200-line run is reported descriptively. No parameter is tuned on FIT or EVAL. Deviations from the published process, all disclosed: none in generation. The layout conversion below is ours.

**Conversion to tokens.** Words are the generator's space-separated strings, glyph-tokenized with `lib10` (version 10b). Line = output line. Paragraph-initial = harness flag. Pages = the generator's own 29-line page counter (reproduced deterministically from `SelfCitationTextGenerator.generateText`; the script asserts every page-initial line is paragraph-initial). Pages are named `f1r, f1v, f2r, …` in generation order (a leaf = two consecutive generated pages). Metadata: `cu = B`, `se = stars`, `hd = 3` (the generator imitates the Recipes section, f103r–f116v, which is `stars`/B/hand 3 in corpus10b). `brk = False`.

**Labels.** The generator produces no labels (DR-03). Primary D follows the battery's own rule: the two C9 metrics (`lab_o_ex`, `lab_att`) are missing and enter D at the cap (|z| = 10). Secondary (reported, not the verdict): D24 over the other 24 metrics, also recomputed for R154 M4c and R157a M5c from their saved z-scores where present.

**Scoring.** All 30 seeds go through `L107.battery`. Primary: `eval_against_target(mean vector over 30 seeds, EVAL battery, sd_half)` (the R154/R157 method, with 30 rather than 4 seeds). Also per-seed D (mean, sd, min, max). Descriptive: the same mean vector against the EVAL Currier-B `stars` pages only.

**Structural checks** (Voynich references from EVAL; for metrics outside the battery the sd is the sd over the 60 halves of the 30 R107 random equal-token page splits, `L107.page_split(107001..107030)`):

| Check | Statistic | T&S pass condition |
|---|---|---|
| S1 q-prefix | `qo-` token share and `qo-` line-start ratio (line-initial share / non-initial share) | both within ±3 sd of Voynich EVAL |
| S2 slot balance | R144/R148 `slot_balance` (R150 cross-battery), mean over 30 seeds | ≥ 0.65 (proposal threshold) |
| S3 line-1 `{p, f}` | ratio of `{p,f,pch,fch,cph,cfh}`-containing tokens per token on paragraph-initial lines vs other lines (R158 definition, pooled) | within ±3 sd of Voynich EVAL |
| S4 R121 leaf turn | `eval_r121_leaf_turn` (n_perm 300) | turn_whole > 1.05, p ≤ 0.02, **and** facing p > 0.05 (R157 no-regression rule) |
| S5 R156 lag-2 rhythm | R156 `s4_counts` lag profile of the `qo-` indicator (lags 2–12, same page), z per lag against 200 within-page token shuffles | z(lag 2) ≥ 3 **and** lag 2 is the maximum-z lag |

S1, S3 and S5 are evaluated on every seed; the pass condition is applied to the seed mean (S1, S3) and to the majority of seeds (S5: ≥ 50% of seeds). Two-sided p for S1/S3 from z vs Voynich; Holm over the T&S-vs-Voynich family (S1a, S1b, S3, plus the S2/S4/S5 p-values where defined).

**Descriptive checks the proposal asks for (no gate):** Timm & Schinner's printed `q`-prefix miss (S1 numbers plus battery `qo_o`), and the exact-repeat rule: adjacent identical tokens per 1,000 same-line pairs, and share of tokens identical to the token at the same position in the previous line, T&S vs Voynich EVAL.

**Arm 1 verdict (fixed now):**
- **TS_COMPETITIVE:** D (primary, 26 metrics) < 5.0678 **and** ≥ 12/14 constraints **and** S2 **and** S5.
- **TS_PARTIAL_OR_FAIL:** anything else. Also reported: whether D ≥ 5.0678, and the number of failed checks among S1–S4 (the proposal's "fails ≥ 3 certified structural constraints").
- **INSTRUMENT_BLIND:** a gating control below fails (the script then stops before EVAL).

## Arm 2a: real line-faithful inventories (FLOR, HP), each corpus scored separately

**Text normalization (fixed now).** FLOR verbatim: drop lines that are only an editorial marker `(f. …)`, `(Column N)`, `(mccc…)` date lines are kept as text; remove the tokens `(indent)`, `???`, parentheses; `|` marks words the scribe wrote joined and is removed without a space (as written). HP TEI: drop `<note>` content and `<del>` content; keep text of `<unclear>`, `<hi>`, `<add>`, `<expan>`; drop `<abbr>` when an `<expan>` sibling exists; `<pc>` end-of-line hyphens are dropped (the word stays split across the line, as written); newline = manuscript line. Both: lowercase, Unicode NFKD with combining marks removed, `j→i`, `v→u` (Latin fold), words = maximal runs of `[a-z0-9]`, units = characters. Page = folio/page (FLOR: each `(f. …)` marker or work starts a page; HP: each DALME folio). Paragraph-initial = first line of a page or a line following a blank line. Lines with no word are dropped. Exact duplicate pages are removed.

**Metrics** (battery code paths): C1 `closure_ratio`; cpl from `line_metrics` (n_null 100); C10+ `wo_res1`, `wo_res2` (30 shuffles inside (page, line position class, first unit, last unit)).

**Voynich reference, size-matched.** For each corpus with N tokens: 30 random whole-page subsamples of `voynich_running` (random page order, pages added until ≥ N tokens; seeds 16120–16149) give mean μ and sd σ per metric. z = (x − μ)/σ.

**Own-shuffle null for each corpus:** within-page token shuffle, 30 seeds (16200–16229): null mean, sd, z, ratio for closure, cpl, wo_res1.

**Gate per corpus:**
- **REAL_LEDGER_MATCH:** cpl ∈ [1.10, 1.30] **and** |z_closure| ≤ 3 **and** |z_wo_res1| ≤ 3.
- **REAL_LEDGER_DIVERGES:** not MATCH, and either (|z| > 3 with Holm-adjusted two-sided p < 0.01 on closure or wo_res1, Holm over the 3 metrics) or (cpl outside [1.10, 1.30] with its folio-bootstrap 95% CI, B = 200, entirely outside the band).
- **REAL_LEDGER_INCONCLUSIVE:** neither.
- **DEFERRED:** fewer than 2,000 tokens or fewer than 300 lines after normalization (data gate).

Arm 2a summary: MATCH or DIVERGES if both corpora agree, otherwise REAL_LEDGER_MIXED.

## Arm 2b: DBNL *Antidotarium Nicolai* (RECIPE_FACET_PROFILE, descriptive only)

Recipes = TEI `div type="section"`; Latin and Middle Dutch sections scored separately (language from the `lang` attribute; if absent, by the share of the 40 most frequent Latin function words). `<note>` content removed. The edition is reflowed, so "lines" are punctuation clauses (split at `.`, `;`, `:`, `¶`; ≥ 2 words). Reported: R150 cross-battery (`slot_balance`, slot gains, K25 metrics, R145) for Latin, Middle Dutch and Voynich EVAL. No gate and no verdict beyond **RECIPE_FACET_PROFILE** (or **DEFERRED** if fewer than 50 recipes parse). Proposal S axes A1/A2 are not run (no sections, no labels in the source).

## Mandatory blind controls (all computed and written to `results161/controls_161.json` before any EVAL comparison; the script stops if any fails)

| Control | Seeds | Gate |
|---|---|---|
| **PC-OWN-HALF** | 1 | `voynich_FIT` vs `voynich_EVAL`: 14/14 constraints and D ≤ 1.20 |
| **NC-SHUF-LINE** (within-line word shuffle of EVAL) | 30 | C10+ met in ≤ 5% of seeds; (C1 and R80/82 both met) in ≤ 5% |
| **NC-SHUF-SECTION** (within-section token shuffle of EVAL, skeleton kept) | 30 | same two FPR gates |
| **NC-PROSE** (`latin_bede`, `italian_prose` reflowed onto the FLOR and onto the HP line-length and lines-per-page distributions; random start) | 30 per language × layout | REAL_LEDGER_MATCH in ≤ 10% of seeds, each cell |
| **PC-ARM2** (Voynich whole-page subsamples at each corpus size, seeds 16150–16179, disjoint from the reference draws) | 30 per size | REAL_LEDGER_MATCH in ≥ 80% |
| **PC-LAG2** (within-page-shuffled EVAL, then for 30% of `qo-` tokens with a same-line position +2, the token there is swapped with a random `qo-` token from another line of the page) | 30 | S5 rhythm detected in ≥ 80% |
| **NC-LAG2** (within-page-shuffled EVAL) | 30 | S5 detected in ≤ 5% |
| **PC-L1PF** (within-page-shuffled EVAL; each `{p,f}` token on a non-initial line is, with probability 0.5, swapped with a random non-`{p,f}` token on a paragraph-initial line of the same page) | 30 | L1 ratio > 1 with within-page permutation p < 0.01 (500 perms) in ≥ 80% |
| **NC-L1PF** (within-page-shuffled EVAL) | 30 | same detection in ≤ 5% |
| **PC-R121** (EVAL tokens shuffled across pages, re-packed into `fNr/fNv` pages of 120 tokens; 20% of each `v` page's tokens overwritten by tokens copied from its `r` page) | 30 | turn_whole > 1.05 and p ≤ 0.02 in ≥ 80% |
| **NC-R121** (same, no copying) | 30 | same detection in ≤ 5% |
| **Harness integrity** | 31 | shipped seed-19 run byte-identical to the published output; harness text = saved text on every seed |

Controls-only smoke tests are allowed after this lock. Any instrument fix goes in an addendum merged before the Voynich evaluation.

## Seeds

T&S 1611–1640; Voynich size-matched reference 16120–16149; PC-ARM2 16150–16179; own-shuffle nulls 16200–16229; NC/PC shuffles 16300–16329 (line), 16330–16359 (section), 16400–16429 (lag-2), 16430–16459 (L1), 16460–16489 (R121), NC-PROSE 16500–16619; folio bootstrap 16700.

## What a null would and would not rule out

TS_PARTIAL_OR_FAIL rules out the published code at its shipped defaults (not the verbal hypothesis, which its authors say a scribe could vary "on the spur of a moment") as a held-out match on this battery. It does not rule out other parameter settings of the same code, other copy-and-modify processes, or the Gaskell & Bowern human-gibberish route. REAL_LEDGER_DIVERGES rules out these specific line-faithful inventories as a structural template for Voynich's line-bounded coupling on these three metrics; it says nothing about inventories in general, other genres, or meaning. RECIPE_FACET_PROFILE is a baseline number, not a test.

## Files

- `scripts161/1610_fetch_controls.py`, `scripts161/TSHarness.java`, `scripts161/1611_proposal_t.py`
- outputs: `results161/controls_161.json` (first), `results161/eval_161.json`
- report: `scripts161/REPORT161_PROPOSAL_T_TS_CODE_REAL_LEDGERS.md`
