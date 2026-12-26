> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration: Round 158, Proposal R (Wave 5d)

**Page-top vs mid-page paragraph line 1: where the line-1 {p, f} gallows excess sits (the medieval "cadel" question)**

Locked 2026-11-26, before any Voynich number for this round was computed. The source is Gemini's Proposal R in `PREREG_OWNER_IDEAS_WAVE5_TEST_PROPOSALS.docx` (Drive), with background in `05_DEEP_RESEARCH_2026-11-26/findings/DR-04_*` (cadels are drawn into the empty top margin and are not a mid-page convention). This round builds on R135 and R149: 84% of bare `p` and 80% of bare `f` sit on paragraph line 1.

No meanings are assigned. Gallows are counted, not read.

## Data and line classes

Corpus: `lib10.load_corpus("voynich_running", version="10b")` (paragraph text only). A *paragraph-first line* is a line whose first token has `pi = True`.

| Class | Definition |
|---|---|
| **TOP_L1** | The first line of a page (`pg`), when that line is a paragraph-first line |
| **MID_L1** | Every other paragraph-first line on the page (it sits under earlier text) |
| **BODY** | All other lines |

Hand (`hd`), Currier (`cu`) and section (`se`) are carried on each line.

## Metrics (token rates per class)

- **M1 (primary):** share of tokens containing any unit in {`p`, `f`, `pch`, `fch`, `cph`, `cfh`}.
- **M2 (secondary):** share of tokens containing a bench p/f unit {`cph`, `cfh`}.
- The split-gallows "bridges" (R140) occur on only 17 lines of the raw transcription and are not encoded in corpus 10b. They are not tested and are listed descriptively from R140.

## Contrasts (one-sided, greater)

- **C1: MID_L1 > BODY.** Statistic: rate ratio. Null: within each page, MID_L1 / BODY labels are permuted among that page's non-top lines (line contents fixed, counts per page fixed).
- **C2: TOP_L1 > MID_L1.** Uses pages that have a TOP_L1 and at least one MID_L1. Statistic: rate ratio. Null: within each such page, the TOP / MID label is permuted among the page's paragraph-first lines.

For Voynich: N = 10,000 permutations, seed 158000. p = (1 + #null ≥ observed) / (1 + N). Holm correction over {C1, C2} within each metric and stratum. Null mean, sd, z and ratio are reported for every test.

**Strata:** all, Currier A, Currier B, and each hand with at least 20 MID_L1 lines.

## Verdicts (per metric; M1 decides the round)

- **PAGE_TOP_ONLY:** C2 has p_holm < 0.01 **and** C1 has p_holm ≥ 0.05 (all text).
- **MID_PAGE_REPLICATED:** C1 has p_holm < 0.01 in all text, Currier A and Currier B; C1's ratio is > 1 in every eligible hand; **and** C2 is not significant (p_holm ≥ 0.01).
- **HYBRID_GRADIENT:** C1 meets the MID_PAGE_REPLICATED conditions **and** C2 has p_holm < 0.01.
- **UNRESOLVED:** anything else (reported as such).

## Controls (all must pass before any Voynich number is read)

Synthetic indicators are planted on the real Voynich line skeleton: same lines, classes and token counts. Each token is marked with base probability b = 0.05. Enrichment e = 3.0 multiplies that probability on the planted class. Each control uses 30 seeds and the full decision procedure, with N = 1,000 permutations.

| Control | Planted signal | Gate |
|---|---|---|
| **PC-MARGIN-CADEL** | Enrichment on TOP_L1 only | Verdict PAGE_TOP_ONLY in ≥ 90% of seeds |
| **PC-PARA-RULE** | Enrichment on all paragraph-first lines (TOP_L1 and MID_L1 equally) | Verdict MID_PAGE_REPLICATED in ≥ 90% of seeds (hand rule applied) |
| **NC-LINE-PERM** | No enrichment (e = 1) | Any non-UNRESOLVED verdict in ≤ 5% of seeds |

If any control fails, the round reports `INSTRUMENT_BLIND` and the Voynich numbers are given without interpretation.

## What the result would and would not mean

- **MID_PAGE_REPLICATED** rules out top-margin cadel geometry as the sole source of the line-1 {p, f} tier.
- **PAGE_TOP_ONLY** would show the tier behaves like documented page-top cadels.
- Neither outcome assigns any meaning to gallows. Paragraph starts are taken from the transcription's paragraph markup. They are not re-derived from the image.

## Files

- `scripts158/1581_page_top_vs_mid_l1.py` writes `results158/controls_158.json` first, then `results158/eval_158.json`.
- Report: `scripts158/REPORT158_PROPOSAL_R_PAGE_TOP_VS_MIDPAGE_L1.md`.
