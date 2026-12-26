> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 49 preregistration: does any keyed reading order make the text more language-like?

Written 2026-11-21, before any round-49 Voynich measurement. Refs #144. Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. "More language-like" below means only that a reordered text scores closer to natural language on the measures fixed here, against controls.

Before this file was written, one timing pilot ran on the **positive control only** (Bede enciphered with the columnar key 3605142 on the page skeleton): the hill climb below recovered the key at length 7 in about 7 s. No Voynich order was scored.

## The question (the project owner, verbatim, issue #144)

> [project hypothesis, see Research Questions in the ledger]

- **H-order (the project owner):** the words are written in a keyed, transposed order. Read in the right order, the text gains the word-to-word structure that language has.
- **H-none:** no tested reading order adds structure beyond what a search of the same size finds in text with no hidden order.

Prior: round G4 rejected column reading as a contender. This round makes that test general: many keyed orders, with the search's own multiplicity measured.

## Data

- Voynich: `lib10.load_corpus("voynich_running", version="10b")` cut to the first 34,873 tokens (`scripts15b/w15b.voynich10b`, the round-15b battery corpus). Circle family: `voynich_all` 10b, tokens with `lt == "circle"`.
- Natural-language controls, in their correct order: `latin_bede`, `italian_dante`, `italian_prose` (Boccaccio), `hebrew_biblical`, `arabic_quran`. Each is 34,873 words on its round-15b skeleton (`world.layout.tokens_for` = `common49.language(name)`).
- Null corpora: within-page shuffled Voynich (`lib10.shuffle_tokens`, seeds 49000-49029) and the Timm-style generated text (`scripts37/sim37.f3_timm`, seeds 49100-49129, cut to 34,873). 30 each.

## Reading orders

A reading order permutes the word tokens inside a block (a page or a paragraph). The skeleton (pages, lines, paragraph starts, `brk` flags) does not move, only the words do. So every order of one corpus has the same pair count, the same frequency spectrum and the same within-page shuffle null.

| Family | Orders (block = page unless stated) | Count |
|---|---|---|
| A line | lines reversed (`rev_lines`); words right-to-left in each line (`rtl`); page reversed; boustrophedon (odd lines reversed; even lines reversed) | 5 |
| B glyph | glyphs reversed in every word (`glyph_rev`); `mirror` = glyph_rev + rtl | 2 |
| C every-nth | read words 0, k, 2k, ... then 1, k+1, ... (k = 2..8), and the inverse of each | 14 |
| D column | word k of each line (column-wise) per page and per paragraph, and the inverse of each | 4 |
| E columnar | columnar transposition decryption per page and per paragraph, key lengths 2-8: exhaustive for lengths 2-6 (873 keys per unit), steepest-descent hill climb for 7 and 8 (swap and relocate moves, 8 random restarts, seeded) | ~2 x (873 + 2 climbs) |
| G circle | circle pages with >= 2 rings: rings reversed; each ring reversed (counter-clockwise); both; spiral (alternate rings reversed, two phases); radial (all page words sorted by angular position (i+0.5)/ring length, then ring); start point rotated by 1/4, 1/2, 3/4 of each ring | 10 |

Columnar decryption: the block was written row by row in rows of width n and read out column by column in key order; a ragged last row gives the first (block length mod n) columns one extra word (`common49.columnar_perm`).

The issue also suggests k taken from the page's plant part count. No such count exists in the data, so this is not run.

## Scores

- **Search objective** (picks the best order inside a family): next-word conditional entropy, `lib10.next_word_cond_entropy` (nwce, within-page pairs), as a ratio to the mean of 30 within-page shuffles of the same corpus. The shuffle null is the same for every order, so this equals ranking by raw nwce. Lower means more next-word predictability.
- **Gain** of a family = ratio(original order) - ratio(best order). Positive = the reordering adds structure.
- **Family B** cannot change any word-level statistic (glyph reversal is a bijection on word types), so its objective and gain use the battery distance below.
- **Battery distance** for the original and for the best order of each family: the round-15b certified battery (`world.features`, F8 weight 0, round-15b scale) as distance to the nearest of the 35 full-size pool languages (`D_nearest`). For a language control, its own language is left out of the pool. Null means for the battery's shuffle-relative features come from the original corpus (30 within-page and 30 glyph-within-word shuffles). This is valid because a within-page reordering does not change either null's distribution. For shuffled Voynich, Voynich's own null means are reused for the same reason (same page contents). `D_gain` = D(original) - D(best order); positive = closer to a language.
- **Pool-free secondary measures** for the same orders: top-50 word MI at distance 1 (excess over shuffle), h2 glyph conditional entropy (`lib10.H2`, across word boundaries), line-boundary distinctiveness (round 37 M21/M22: `profile_stat` js_first of line-first and js_last of line-last words). These are reported only and carry no verdict weight.

## Controls

**Positive controls (each family must pass first).** 30 seeds. Each seed rotates the control text to a different start (offset 7919·s + 1), so the 30 runs use different passages. Recovery means the search's best order is exactly the inverse of the enciphering order.
- PC-E: Bede and Dante enciphered by columnar transposition per page with a random key (seeded) of length 3, 5 and 7. The full family-E search (both units, all lengths 2-8) must return page | n | the true key. Pass: >= 90% of seeds in each of the 6 language x length cells.
- PC-A: Bede and Dante enciphered by boustrophedon (odd lines), by reversed lines and by right-to-left lines. The family-A best order must be the enciphering order (all three are self-inverse). Pass: >= 90% in each cell.
- PC-C: enciphered by every-5 (recovery `every5_inv`) and by every-3_inv (recovery `every3`). PC-D: enciphered column-wise per page (recovery `col_page`). Same 90% bar.
- PC-B: Bede and Dante with glyphs reversed in every word. Among {as is, glyph_rev, mirror}, glyph_rev must have the smallest D_nearest (own language left out). Null means are computed once per language at offset 0 and reused for its 30 seeds. Same 90% bar.
- PC-G: Bede laid on the circle skeleton (offset per seed), enciphered with each circle order (with the inverse where it is not self-inverse). The family-G best must be the recovering order. Same 90% bar.
- A family whose positive control fails is **uninformative**: it stays in the Holm count but cannot give a positive result.

**Negative controls: natural language in correct order.** Every family's search runs on the five language controls. Expected: no improvement. A control "shows improvement" if its gain is > 0 **and** its z against the shuffled-Voynich null of the same family is >= 1.645. A family where any language control shows improvement is flagged as **search-biased**, and a Voynich positive there is not read as a hidden order.

**Multiplicity nulls.** The identical search, with the same order set and the same hill-climb budget, runs on 30 shuffled-Voynich and 30 Timm corpora. For each family the null is the distribution of best gains. Family G uses its own nulls: 30 within-page shuffles of the circle text and 30 Timm texts laid on the circle skeleton (`common36.timm_tokens`), plus Bede on the circle skeleton as its language control.

## Verdict rules

1. For each family f: z_s = (G_V - mean)/sd against shuffled Voynich, and z_t the same against Timm. p_f = 1 - Phi(min(z_s, z_t)) (one-sided, the weaker of the two). The empirical rank among the 30 is also reported.
2. Holm over the 6 families (A, B, C, D, E, G) at alpha = 0.05.
3. A family **finds a language-like order** if it passes its PC, is not search-biased, is Holm-significant with G_V > 0, **and** D_gain > 0 (word families; family G has no battery and needs only the nwce criteria). Holm-significant with D_gain <= 0 is reported as "more word-to-word structure, but not closer to any language".
4. **Overall:** if no family finds a language-like order, the answer is "no tested keyed reading order makes the Voynich text more language-like than the same search finds in text with no hidden order". If one or more families do, the order is a **candidate (not certified)**. It is not a reading and no meaning is attached.
5. Own-shuffle nulls: the Voynich original order's nwce ratio is reported with its 30-seed within-page shuffle (mean, sd, z), and so is each best order's.

## Outputs

`scripts49/common49.py` (orders, search, scores), `490_pc.py` (positive controls), `491_search.py` (Voynich, language controls, 60 null corpora), `492_circles.py` (family G and its controls), `493_verdict.py`. Results in `results49/`. Report `scripts49/REPORT49_READ_ORDER.md`. CPU only, at most 4 workers, no network.
