# Round 161 Report: Proposal T (Wave 5f), the published Timm & Schinner code and real period inventories

**Verdicts:**
- **Arm 1:** `TS_PARTIAL_OR_FAIL`. The unmodified published generator scores D = 6.39 (2/14 constraints, 8/26 metrics) on held-out `voynich_EVAL` and fails all five structural checks.
- **Arm 2a:** `REAL_LEDGER_DIVERGES`. Both real line-faithful inventory corpora diverge from Voynich, in opposite directions.
- **Arm 2b:** `RECIPE_FACET_PROFILE`, a descriptive baseline for the DBNL *Antidotarium Nicolai*.
- **Rugg table and grille:** `UNIMPLEMENTABLE_WITHOUT_INVENTION`. Logged and not run (DR-03).

**Files:**
- Prereg: `scripts161/PREREG161_PROPOSAL_T_TS_CODE_REAL_LEDGERS.md` (PR #593).
- Addendum A: `scripts161/PREREG161_ADDENDUM_A.md` (PR #594). Locked after a controls-only smoke test and before any evaluation.
- Scripts:
  - `1610_fetch_controls.py` fetches the data. Raw files are git-ignored in `data161/raw/`; sha256 sums are in `manifest_161.json`.
  - `TSHarness.java` runs the jar.
  - `1611_proposal_t.py` runs the round.
- Results: `results161/controls_161.json` (written first), `results161/eval_161.json`, and `results161/smoke_161.json` (the controls-only smoke run behind Addendum A).
- Runtime: 1,101 s on 14 processes.

No meanings are assigned. All results are numbers against controls. "Inventory", "recipe" and "slot" name data sources and instrument parts. They are not readings of the text.

## What was run, and how faithful it is

### Timm & Schinner

- **Code:** the repository at commit `a6ede22` (MIT licence, Zenodo 10.5281/zenodo.2531632), using the shipped `executable/text-generator.jar` unmodified.
- **Integrity check:** with the shipped `conf.properties` (seed 19), the jar reproduces the shipped `generate/generated_text.txt` byte for byte. On every seed, the harness's text equals the generator's own saved file.
- **What the harness does:** it calls the public constructor, which generates and saves the text. It then reads the paragraph-initial line lists by reflection. It draws no random numbers.
- **Settings changed:** only the seed (1611–1640), `text.lines_to_create = 1937` (sized to the EVAL token count) and the output path. Every other parameter is the shipped default: same-position probability 28, add/remove 20 / combine/split 30 / replace 50, reuse-last 10, curve-line glyph rule, `top` suggestions, 55-character lines, 29-line pages.
- **Our deviations,** all in layout conversion rather than generation:
  - EVA glyph tokenization (lib10, 10b).
  - Pages from the generator's own 29-line counter, named `f1001r, f1001v, …`.
  - Metadata set to stars / B / hand 3, which is the Recipes section the generator imitates.
- **Labels:** the generator produces none. The two C9 metrics therefore enter D at the cap, which is the battery's own rule. D24, which leaves them out, is reported as well.

### Real controls

- **FLOR:** FromThePage "Verbatim Plaintext" of DALME Florentine Wards, Magistrato dei pupilli avanti il Principato 4 (Florence, 1380s). 11,299 tokens, 2,537 manuscript lines, 15 pages.
- **HP:** the 13 DALME Historical Pharmacopeias records dated before 1450 (Genoa 1259 to Aix 1442). Transcriptions come from `data.dalme.org/transcriptions/<id>/`, which carries the TEI with manuscript lines as newlines. 38,899 tokens, 5,390 lines, 201 folios. The licence is ODC-By 1.0.
- **DBNL *Antidotarium Nicolai*:** van den Berg 1917, TEI XML. 199 Latin recipes (20,464 tokens) and 160 Middle Dutch recipes (13,422 tokens).

## Controls (all PASS after Addendum A; written before any evaluation)

| Control | Seeds | Gate | Result | Pass |
|---|---|---|---|---|
| Harness integrity | 31 | shipped seed 19 byte-identical; harness text = saved text | identical; 30/30 | PASS |
| PC-OWN-HALF | 1 | 14/14, D ≤ 1.20 | 14/14, D 0.983 | PASS |
| NC-SHUF-LINE (within-line shuffle) | 30 | line-coupling FPR ≤ 0.05 | 0/30. **C10+ FPR 10/30 = 0.33, so C10+ is INSTRUMENT_BLIND as a pass criterion (Addendum A)** | PASS (line) |
| NC-SHUF-SECTION | 30 | C10+ FPR and line FPR ≤ 0.05 | 0/30 and 0/30 | PASS |
| PC-LAG2 / NC-LAG2 | 30 / 30 | power ≥ 0.80 / FPR ≤ 0.05 | 1.00 (mean z₂ 19.4) / 0.00 (mean z₂ −0.16) | PASS |
| PC-L1PF / NC-L1PF | 30 / 30 | power ≥ 0.80 / FPR ≤ 0.05 | 1.00 / 0.00 (mean ratio 1.18, z +0.3) | PASS |
| PC-R121 / NC-R121 | 30 / 30 | power ≥ 0.80 / FPR ≤ 0.05 | 1.00 (turn 1.089, mean p 0.003) / 0.00 (turn 1.001) | PASS |
| PC-ARM2 FLOR / HP (Voynich page subsamples at 11,299 / 17,489 tokens) | 30 / 30 | MATCH ≥ 0.80 | 1.00 / 0.97 | PASS |
| NC-PROSE Bede × FLOR, Italian × FLOR, Bede × HP, Italian × HP | 30 each | MATCH ≤ 0.10 | 0.00 each (cpl 1.04–1.08, closure 0.97–1.00) | PASS |

Notes on these controls:
- The positive controls reach full power with planted effects of preregistered size. The negative controls sit near their null means, so none of the detectors is saturated on the nulls.
- **Addendum A, fix 1:** HP (38,899 tokens) is larger than all of `voynich_running` (35,070). A size-matched reference at full HP size was therefore degenerate (sd 0). HP is now scored as the median over 30 whole-folio subsamples of 17,489 tokens each.

## Arm 1: the published Timm & Schinner code on held-out `voynich_EVAL`

### Battery score

| Simulator | D (26 metrics) | D24 (no C9) | Constraints | Metrics |
|---|---:|---:|---:|---:|
| **Timm & Schinner, published code (30-seed mean vector)** | **6.388** | 5.990 | 2/14 (SPEC, R106) | 8/26 |
| Per-seed D | 6.65 ± 0.23 (min 6.20, max 7.10) | | | |
| R154 M4c (proposal's bar) | 5.068 | 5.252 | 4/14 | 12/26 |
| R157a M5c (current record) | 4.059 | 4.214 | 4/14 | 13/26 |
| R150 shuffled-Voynich NC / Culpeper prose NC | 5.47 / 7.17 | | | |
| Same mean vector against EVAL Currier-B `stars` pages (descriptive) | 6.773 | | 3/14 | |

- The published code sits between shuffled Voynich and prose.
- No single seed comes within 1.1 of M4c's D.
- With C10+ forced to "not met" (Addendum A), the constraint count stays 2/14, because C10+ was not met anyway.

**Largest misses (z vs EVAL):**

| Metric | z | Notes |
|---|---:|---|
| R_ls | −78.6 | no `d/s/t/y` line-start front unit |
| qo_o | +25.6 | |
| phi_ex | −17.9 | |
| closure | +16.8 | 0.838 against Voynich's small value: copying crosses line breaks, so C1 fails |
| F1 | −13.5 | |
| mg_excl | −7.7 | |
| bare_ratio | +7.5 | |
| h2 | −6.7 | 2.43, lower than Voynich |
| cpl | −4.4 | 1.146 |

The two met constraints are the SPEC spectrum and R106 wrap. Those are the ones built around copying from nearby text.

### Structural checks

Each T&S value is the 30-seed mean. The "± sd" in the Voynich column is the sd over 60 random page halves.

| Check | Timm & Schinner | Voynich EVAL | z | p_holm | Pass |
|---|---|---|---:|---:|---|
| S1a `qo-` token share | 0.035 ± 0.009 | 0.148 ± 0.006 | −18.6 | < 1e-15 | no |
| S1b `qo-` line-start ratio | 1.11 | 0.80 ± 0.07 | +4.4 | 4e-5 | no |
| S2 slot balance (R144/R148) | 0.41 ± 0.12 | 0.87 | — | — | no (< 0.65) |
| S3 line-1 `{p,f}` ratio | 125.7 ± 40.8 | 17.6 ± 1.3 | +82 | < 1e-15 | no |
| S4 R121 leaf turn | turn 1.066 vs facing 1.070 (median p 0.045 / 0.028); passes on 3/30 seeds | turn > 1.05 with facing null (R121) | — | 0.090 (median turn p) | no |
| S5 lag-2 `qo-` rhythm | mean z(lag 2) +0.60; detected on 2/30 seeds | z(lag 2) +3.77 (obs 539 vs null 475.8 ± 16.8, ratio 1.13), the peak lag | — | 0.41 (median) | no |

- **TS_COMPETITIVE** needed D < 5.0678, ≥ 12/14 constraints, S2 and S5. None of the four holds.
- **D ≥ 5.0678 holds,** and 4 of the S1–S4 checks fail. That meets the proposal's own TS_PARTIAL_OR_FAIL definition twice over.

### Descriptive checks the proposal asked for

- **The printed `q`-prefix miss replicates.** The code produces about a quarter of Voynich's `qo-` rate (3.5% vs 14.8%). Its `qo-` also sits slightly *above* the line-start average, whereas Voynich's is depleted at line start (R156).
- **Paragraph-initial gallows overshoot.** The 94% gallows rule makes the line-1 `{p,f}` tier about 7× steeper than Voynich's.
- **The exact-repeat rule does not suppress repeats in practice.** Algorithm 1 as printed emits a word only if it differs from its source. The code, however, accepts a word equal to the previous word with probability 0.5.
  - The output has *more* adjacent identical tokens than Voynich: 11.5 vs 8.7 per 1,000 same-line pairs (z +5.4).
  - It has twice Voynich's share of tokens identical to the token above them in the previous line: 1.9% vs 0.96%, z +11.4. This is the signature of the 28% same-position source rule.
- **Page coupling is sequential, not leaf-specific.** Same-leaf turns (1.066) and open-spread facings (1.070) are equally coupled. This is what a copier drawing on the previous page produces. Voynich instead couples turns and not facings (R121).

## Arm 2a: real line-faithful inventories against Voynich's line-bounded coupling

Both corpora are compared with size-matched Voynich page subsamples (30 draws). Own-shuffle nulls are within-page token shuffles (30 seeds).

| Corpus | Metric | Value | Voynich size-matched (mean ± sd) | z | p_holm | Own-shuffle null (mean ± sd, z, ratio) |
|---|---|---:|---:|---:|---:|---|
| **FLOR** (Florence, 1380s) | closure (C1) | 0.273 | 0.470 ± 0.045 | −4.4 | < 1e-4 | 0.992 ± 0.068, z −10.6, ratio 0.27 |
| | cpl | **3.48** (folio bootstrap CI 2.47–4.12) | 1.194 ± 0.026 | +88 | < 1e-15 | 1.174 ± 0.123, z +18.8, ratio 2.96 |
| | wo_res1 (C10+) | 0.173 | 0.019 ± 0.004 | +36.7 | < 1e-15 | −0.001 ± 0.003, z +56 |
| **HP** (13 records, 1259–1442; median of 30 subsamples) | closure (C1) | **1.009** | 0.409 ± 0.036 | +16.5 | < 1e-15 | 1.025 ± 0.069, z −0.2, ratio 0.98 |
| | cpl | 1.20 (subsample range 1.07–1.29) | 1.185 ± 0.013 | +1.3 | 0.20 | 1.001 ± 0.062, z +3.3, ratio 1.20 |
| | wo_res1 (C10+) | 0.057 | 0.021 ± 0.003 | +12.3 | < 1e-15 | 0.000 ± 0.002, z +32 |

**FLOR** has line closure: each line is one item ("1 botte di barili viiiio"), so C1 holds. But it overshoots Voynich on every axis:
- the line break is more closed than Voynich's;
- neighbouring lines share about three times the shuffle rate of one-edit variants, because item formulas repeat line after line (cpl 3.48, where DR-04's Durham/Richmond warning was > 1.40);
- within-line word order is nine times Voynich's residual.

**HP** shows no closure at all: its line break behaves like a random junction (closure equals its own shuffle null). This is consistent with these notarial and shop inventories running their Latin, Provençal, Catalan or Italian text on across lines (an inference: line-to-line continuity was not coded separately). Its cpl, however, does fall inside the 1.10–1.30 band (1.20). So cpl alone does not single out line-bounded text: running text in which formulas recur can reach 1.20.

**Verdict.** Neither corpus meets REAL_LEDGER_MATCH, and both meet DIVERGES (closure, and wo_res1, |z| > 3 with p_holm < 0.01). Arm 2a reads `REAL_LEDGER_DIVERGES`.

## Arm 2b: DBNL *Antidotarium Nicolai* compound-recipe baseline (descriptive)

R150 cross-battery on recipe text. The edition is reflowed, so lines are punctuation clauses.

| Corpus | slot_balance | gain init / med / fin | K25 dH2 / dH3 / ARI | R145 dH / OFC |
|---|---:|---|---|---|
| Latin 1471 text (199 recipes, 20,464 tokens) | 0.088 | 0.014 / 0.010 / 0.113 | 0.336 / 0.398 / 0.154 | 0.340 / 0.838 |
| Middle Dutch (160 recipes, 13,422 tokens) | 0.075 | 0.054 / 0.006 / 0.076 | 0.465 / 0.566 / 0.108 | 0.340 / 0.826 |
| Voynich EVAL | 0.871 | 0.108 / 0.094 / 0.097 | −0.005 / −0.048 / 0.029 | 1.067 / 0.960 |

A real compound pharmacopoeia behaves like other natural-language controls on these metrics:
- slot information sits almost entirely in word endings, giving a balance of about 0.08;
- the K25 cluster entropies are high;
- within-word order is weak.

Voynich is the opposite on all three. This is the baseline Proposal S and M5 asked for. It is not a test.

## What this rules out (narrowly)

- **The published Timm & Schinner code at its shipped defaults,** run unmodified at matched size, is not a held-out match to Voynich on the R107_v2 battery. It sits at D 6.39 (2/14). That is worse than the verbal-model-based simulators M4c (5.07) and M5c (4.06), and worse than within-page-shuffled Voynich (5.47). It reproduces its authors' admitted `q`-prefix miss, the line-crossing copying that fails C1, sequential (not leaf-specific) page coupling, a far too steep paragraph-initial gallows tier, no lag-2 `qo-` rhythm and a 0.41 slot balance.
- **This does not test the self-citation hypothesis in general.** It does not cover other parameter settings of the same code (the authors report that 10–20% of their parameter space fits their own chosen statistics), the authors' "spur of the moment" variations, or human-gibberish production (Gaskell & Bowern).
- **The two real period inventory sources tested here do not reproduce Voynich's line-bounded coupling.** The Florentine item lists are line-closed but much too formulaic (cpl 3.5, word order 9×). The DALME apothecary/notarial inventories are not line-closed (closure 1.0, prose-like). So "real line-faithful inventory" does not by itself give Voynich's combination of closed lines, cpl ≈ 1.19 and mild within-line order. This says nothing about other inventory traditions, other genres, or meaning.

## Limits

- **C10+ is uncertified as a pass criterion in this round** (NC-SHUF-LINE FPR 0.33). Voynich's within-line order is too mild for wo_res at ±2 SD to separate it from a within-line shuffle. The wo_res values above still count as divergences, because every divergence here is in the *over* direction, whereas the failed control is about shuffled text being falsely *accepted*. The Voynich subsamples of PC-ARM2 met MATCH in 30/30 (FLOR size) and 29/30 (HP size).
- **The Arm 1 D includes the label penalty,** because the generator makes no labels. D24 without C9 is 5.99, still above M4c's D24 of 5.25 and M5c's 4.21.
- **Only one parameter setting (the shipped defaults) was run.** No tuning was done, by design (faithful benchmark). The seed line f103v.P.9 is a real Voynich line, inherited from the published configuration.
- **FLOR is small:** 15 pages, and its transcription is marked 45% "needs review" on FromThePage. Two HP records (Francescho di Pagolo 1383 and Deo di Vanni 1386, both MPAP 4) come from the same archival series as FLOR, so the two corpora are not fully independent.
- **HP text normalization is ours:** TEI notes and deletions dropped, end-of-line hyphens dropped with the word left split across the line. Folios without a transcription were skipped (Falorni 15 of 62).
- **The proposal's NC-PROSE examples were substituted.** OVI Datini letters and the Tripodi 2019 Morelli *Ricordi* are not cleanly fetchable by a small script, so the repo's `latin_bede` and `italian_prose` were used instead.
- **The DBNL text is an edited, reflowed edition.** Its "lines" are clauses, so it informs slot structure only, not layout.
- **Licences:** DALME data is ODC-By 1.0. FromThePage states no licence for these works, and DBNL marks the edition as possibly in copyright. All raw text is git-ignored and only derived statistics are published.

## Not done

- **Rugg grille:** not run (`UNIMPLEMENTABLE_WITHOUT_INVENTION`, DR-03).
- **Proposal S axes A1 and A2 on the *Antidotarium*:** not run, because the source has no sections and no labels.
- **DALME Florentine Wards records inside DALME itself (62 records):** not fetched. The DALME record listing is rendered client-side, so only the FromThePage MPAP 4 export and the 13 listed HP records were used.
