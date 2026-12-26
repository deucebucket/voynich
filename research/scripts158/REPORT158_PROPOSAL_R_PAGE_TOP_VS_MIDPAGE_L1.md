# Round 158 Report: Proposal R, page-top vs mid-page paragraph line 1 (the cadel question)

**Preregistration:** `PREREG158_PROPOSAL_R_PAGE_TOP_VS_MIDPAGE_L1.md` (#572), locked before any Voynich number.
**Script:** `scripts158/1581_page_top_vs_mid_l1.py`.
**Outputs:** `results158/controls_158.json`, `results158/eval_158.json`.

No meanings are assigned. Gallows are counted, not read.

## Verdict: `HYBRID_GRADIENT` (primary metric M1)

The line-1 {p, f} excess is a **paragraph-start rule that holds mid-page**, with an additional, smaller excess on the page's top line. Top-margin cadel geometry is **not** its sole source.

| Line class | Lines | M1: tokens with p / f / pch / fch / cph / cfh | M2: bench cph / cfh |
|---|---:|---:|---:|
| TOP_L1 (page's first line, a paragraph start) | 207 | **27.5%** | 3.8% |
| MID_L1 (paragraph start under earlier text) | 533 | **20.1%** | 2.0% |
| BODY (all other lines) | 3,390 | **1.3%** | 0.33% |

| Contrast (M1; within-page label permutation, N = 10,000) | All | Currier A | Currier B |
|---|---|---|---|
| C1: MID_L1 / BODY | **15.3×**, p_holm 0.0004 | 15.1×, 0.0004 | 15.5×, 0.0004 |
| C2: TOP_L1 / MID_L1 | **1.36×**, p_holm 0.0002 | 1.46×, 0.0004 | 1.36×, 0.0038 |

C1 holds in every hand with enough mid-page paragraph starts: hand 1 15.7×, hand 2 14.7×, hand 3 17.4×. Hands 4 and 5 have fewer than 20 MID_L1 lines and were not tested.

**M2 (bench cph/cfh, secondary):** `MID_PAGE_REPLICATED`.
- C1 is 6.0× (all), 6.2× (A) and 9.3× (B), all p_holm 0.0004.
- C2 is 1.87×, but p_holm 0.12, so not significant (the counts are small).

## Controls (all PASS)

Planted indicators were placed on the real line skeleton: base rate 5%, enrichment 3×, 30 seeds, full decision procedure.

| Control | Gate | Result |
|---|---|---|
| PC-MARGIN-CADEL (enrichment on TOP_L1 only) | PAGE_TOP_ONLY ≥ 90% | **27/30 = 90%**. Passes exactly at the gate; the other 3 were UNRESOLVED |
| PC-PARA-RULE (enrichment on all paragraph starts) | MID_PAGE_REPLICATED ≥ 90% | 30/30 |
| NC-LINE-PERM (no enrichment) | any verdict ≤ 5% | 0/30 |

## What this does and does not show

- **Ruled out, narrowly:** the line-1 p/f tier is not confined to the top line of the page, the place where documented 1350–1450 cadels sit (DR-04). Paragraph starts deep in the page carry it at ~15× the body rate, in both Currier languages and in hands 1–3.
- **Also shown:** page-top paragraph starts carry somewhat more (1.36×). This fits a top-margin amplification. It could also come from page-first paragraphs differing in other ways, for example as the start of a new topic or herbal entry. This round does not separate those.
- **Caveats:**
  - Paragraph starts come from the transcription's paragraph markup, not the image.
  - The cadel positive control passed exactly at 90%.
  - Split-gallows "bridges" (R140, 17 lines) are not in corpus 10b and were not tested.
- **Not claimed:** no meaning is given to gallows or to paragraph starts.
