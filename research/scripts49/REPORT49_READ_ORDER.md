> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 49: does any keyed reading order make the text more language-like? (issue #144)

No decipherment is claimed and no meanings are assigned. "More language-like" means only a better score on the measures fixed in `scripts49/PREREG49_READ_ORDER.md` (PR #236), judged against controls.

## Verdict

**No tested keyed reading order makes the Voynich text more language-like than the same search finds in text with no hidden order.**

Every word-order family makes Voynich *worse*. The transcribed order already has next-word structure: nwce ratio 0.971 against its 30 within-page shuffles, z -30. Reading in a keyed order removes most of it. The best columnar key leaves a ratio of 0.996, the best every-nth order 0.995 and the best column-wise order 0.994. Each of these best orders also moves Voynich *farther* from the nearest pool language (D_gain -0.11 to -0.14). The same search on shuffled Voynich and on Timm text finds small chance gains of +0.001 to +0.004, and Voynich falls far below that (z -10 to -24). Correctly ordered Latin, Italian, Hebrew and Arabic behave the same way as Voynich (negative gains). Voynich looks like a text that is already in its reading order, or in an order a transposition would not improve.

Limits on this answer: the line family (reversed lines, right-to-left) and the circle family failed their positive controls. These families cannot detect a reversal of reading direction, so the verdict does not cover direction.

## The question (the project owner, verbatim, issue #144)

> [project hypothesis, see Research Questions in the ledger]

## What was done

- **Corpus:** Voynich = `voynich_running` 10b, the first 34,873 tokens (the round-15b battery corpus). A reading order moves only the words inside a page or paragraph. The page and line skeleton stays fixed, so every order of one corpus has the same pair count and the same shuffle null.
- **Families:**
  - A, line orders (5): reversed lines, right-to-left, page reversed, two boustrophedons.
  - B, glyph orders (2): glyphs reversed in every word; mirror (glyph reversal plus right-to-left).
  - C, every-nth word (14): k = 2..8 and the inverse of each.
  - D, column-wise (4): word k of each line, per page and per paragraph, and the inverses.
  - E, columnar transposition: per page and per paragraph, keys of length 2-8. Lengths 2-6 were searched exhaustively (873 keys per unit); lengths 7-8 by hill climb with 8 restarts.
  - G, circle pages (9 orders): rings reversed, counter-clockwise, spirals, radial, start-point rotations.
- **Search objective:** next-word conditional entropy (`lib10.next_word_cond_entropy`) as a ratio to the within-page shuffle. **Gain** = ratio(original) - ratio(best order); positive means more structure. Family B uses the battery distance instead, because glyph reversal leaves every word-level statistic unchanged.
- **Language-likeness:** the round-15b certified battery, as distance to the nearest of 35 pool languages (`D_nearest`; for a language control its own language is left out). Pool-free measures (top-50 MI excess, h2, round-37 line-edge JS) are reported only.
- **Multiplicity:** the identical search was run on 30 shuffled-Voynich and 30 Timm corpora, plus five correctly ordered languages. p comes from the weaker z of the two nulls, with Holm over the 6 families.

## Controls

### Positive controls (30 seeds; each seed uses a different passage of the control text)

| Family | Enciphering | Latin (Bede) | Italian (Dante) | Pass (>= 90%) |
|---|---|---|---|---|
| E columnar | key length 3 | 100% | 100% | yes |
| E columnar | key length 5 | 100% | 100% | yes |
| E columnar | key length 7 | 100% | 96.7% | yes |
| A line | boustrophedon (odd lines) | 100% | 100% | |
| A line | reversed lines | 53% | 50% | **no** |
| A line | right-to-left lines | 53% | 50% | **no** |
| C every-nth | every-5 | 100% | 100% | yes |
| C every-nth | every-3 inverse | 100% | 100% | yes |
| D column | column-wise per page | 100% | 100% | yes |
| B glyph | glyphs reversed | 100% | 100% | yes |
| G circle | 9 orders, Bede on the circle skeleton | 27-100% per order (radial 100%, ring reversal 27%) | | **no** |

For E, recovery means the full search over both units and all key lengths 2-8 returned exactly page | n | the true key.

**Why A and G fail:** reversing a whole page keeps every adjacent pair and only flips its direction. Next-word entropy barely changes (Bede: 3.3363 forward, 3.3330 page reversed). When the cipher is "reversed lines", reading it right-to-left gives back the plain text read backwards, which scores the same as the plain text. The search picks between the two by chance, about 50%. Pair statistics cannot tell the right order from the same order read backwards. Under the prereg, A and G are therefore **uninformative**: they stay in the Holm count but cannot give a positive. Boustrophedon, which breaks pairs, is recovered every time.

### Natural-language search null (correct order; gain, best order in brackets)

| Family | Bede | Dante | Boccaccio | Hebrew | Arabic |
|---|---|---|---|---|---|
| A line | -0.0006 (rev_page) | -0.0000 (rev_page) | -0.0001 (rev_page) | +0.0003 (rev_page) | +0.0000 (rev_page) |
| B glyph (D gain) | -0.294 | -0.050 | -0.077 | -0.013 | **+0.138 (mirror)** |
| C every-nth | -0.048 | -0.073 | -0.077 | -0.070 | -0.105 |
| D column | -0.058 | -0.091 | -0.104 | -0.133 | -0.201 |
| E columnar | -0.057 | -0.087 | -0.101 | -0.135 | -0.205 |

The search finds no improvement in correctly ordered text for C, D and E. The A gains are tiny, below the search noise. Family B is flagged **search-biased**: mirror-reading the transliterated Qur'an brings it 0.14 closer to its nearest other pool language. So a glyph-reversal gain would not be evidence of hidden order in any case.

## Voynich against the multiplicity nulls

| Family | Voynich best order | Gain | Shuffled null mean (sd), max | z_s | Timm null mean (sd), max | z_t | Holm p | D_gain | PC |
|---|---|---|---|---|---|---|---|---|---|
| A line | rtl | -0.0001 | +0.0006 (0.0006), +0.0020 | -1.2 | +0.0009 (0.0009), +0.0031 | -1.2 | 1 | -0.045 | FAIL |
| B glyph | mirror | -0.143 (D) | -0.129 (0.0014) | -10.0 | +0.0004 (0.0008) | -171 | 1 | -0.143 | pass, search-biased |
| C every-nth | every2 | -0.0237 | +0.0018 (0.0011), +0.0042 | -23.5 | +0.0013 (0.0015), +0.0041 | -16.1 | 1 | -0.125 | pass |
| D column | col_par | -0.0226 | +0.0011 (0.0011), +0.0032 | -21.1 | -0.0000 (0.0022), +0.0036 | -10.4 | 1 | -0.109 | pass |
| E columnar | paragraph, key 31270645 | -0.0245 | +0.0039 (0.0012), +0.0068 | -23.5 | +0.0031 (0.0014), +0.0061 | -19.4 | 1 | -0.133 | pass |
| G circle | rot50 | +0.0078 | +0.0058 (0.0035), +0.0137 | +0.6 | +0.0061 (0.0035), +0.0142 | +0.5 | 1 | n/a | FAIL |

No family is Holm-significant, so no family finds a language-like order. Best overall Voynich order: rtl in family A, gain -0.0001, i.e. no change. Best informative family: E columnar (paragraph, key 31270645), gain -0.0245 against a shuffled-null best gain of +0.0039 ± 0.0012.

### Own-shuffle nulls (Voynich, 30 within-page shuffles: nwce mean 4.5300, sd 0.0043)

| Order | nwce ratio | z vs shuffle |
|---|---|---|
| original | 0.9714 | -30.1 |
| best A (rtl) | 0.9715 | -30.0 |
| best B (mirror) | 0.9738 | -27.6 |
| best C (every2) | 0.9951 | -5.2 |
| best D (col_par) | 0.9940 | -6.3 |
| best E (paragraph, 8) | 0.9959 | -4.3 |

### Secondary measures (reported only)

| Corpus / order | D_nearest | nwce ratio | MI1 excess | h2 | line-first JS | line-last JS |
|---|---|---|---|---|---|---|
| Voynich original | 1.443 (Classical Chinese) | 0.971 | 0.062 | 2.608 | 0.141 | 0.064 |
| Voynich best C | 1.568 | 0.995 | 0.009 | 2.674 | 0.003 | 0.003 |
| Voynich best D | 1.552 | 0.994 | 0.009 | 2.675 | 0.009 | 0.005 |
| Voynich best E | 1.576 | 0.996 | 0.005 | 2.678 | 0.006 | 0.002 |
| Shuffled Voynich, original (mean) | 1.595 | 1.000 | 0.000 | 2.677 | 0.003 | 0.002 |
| Timm, original (mean) | 1.462 | 0.991 | 0.008 | 3.889 | 0.001 | 0.001 |

The transposition orders push Voynich toward its own shuffle on every measure: MI, h2 across word boundaries, and the strong line-edge effects. The line-edge effects (line-first JS 0.141) belong to the transcribed line positions. A transposition moves words off the line edges and the effect disappears. This is what is expected if the line structure was written in the order we read it.

## Limits

- **Direction is not tested.** Pair statistics cannot tell an order from its reverse, so families A and G are uninformative by rule. A right-to-left or bottom-to-top reading of whole lines or pages is neither supported nor ruled out.
- **Only these orders were tested.** The family list is fixed. Keys longer than 8, keys that change from page to page, transpositions across pages, and the issue's "k = plant part count" (no such count exists in the data) were not tested.
- The family-E search is complete for keys up to length 6 and a hill climb for lengths 7-8 (100% recovery on the controls). One key shared by all pages was assumed.
- Family B is search-biased (Arabic in correct order "improves" under mirror reading). Voynich gets worse under it in any case.
- The circle text is small (2,347 tokens on 24 pages), and its positive control fails for 8 of 9 orders.
- No meanings are assigned to anything here.

## Deviations

- 2026-11-21 D1: the prereg table gave 10 circle orders; the list itself names 9 (rings reversed, ccw, both, two spirals, radial, three rotations), and 9 were run.
- 2026-11-21 D2: the positive controls finished before the search (as planned), but the search started about 4.5 h later because the machine was shared. Nothing was changed in between. The search ran niced (nice 10), with 4 workers.

## Files

`scripts49/common49.py` (orders, search, scores), `490_pc.py`, `491_search.py`, `492_circles.py`, `493_verdict.py`. Results: `results49/pc.json`, `search.jsonl`, `circles.json`, `voynich_null_means.json`, `verdict.json`, `tables.md`, logs.
