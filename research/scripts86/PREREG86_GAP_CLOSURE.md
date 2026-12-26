# Round 86 preregistration: closure at drawing gaps inside a line (issue #325)

Written 2026-11-21 and merged before any round-86 Voynich statistic is computed. Refs #325 (review 2 proposal 2, `review/REVIEW_69_79.md` section 5). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

K42 (C1) says that no glyph or word dependence crosses the line break, while dependence inside the line is strong (round 51, round 70, round 74). It does not say what a "line" is. It could be a unit of composition, or it could be any place where the writing stopped. Many Voynich lines are cut by a drawing (a plant stem, a figure) into two or more segments on the same baseline. ZL3b marks these with `<->` (and `<~>` on f34r).

- **Line as unit (line composer):** the junction across a drawing gap behaves like an ordinary within-line junction. It is coupled at the within-line size for its n, and the words beside the gap are ordinary mid-line forms.
- **Run of writing as unit (segment composer):** the junction across a drawing gap behaves like a line break. Coupling is at null, and the words beside the gap carry line-edge forms: line-start forms after the gap (s/d/t-type first glyphs, alternation with the line's first glyph) and line-end forms (the m/g class) before it.

## Known before this file (disclosure)

- Round 70: break vs within-line z for G/P/W (S0 G break +0.02 against matched within-line +36.3 at n 3,283; W -0.07 against +11.6). Round 82: line pairs both split by a stem (457) are coupled to each other like unsplit pairs (one-edit ratio 1.21, z +5.3). That is a between-line measure and says nothing about the junction across the gap.
- Structural counts from the gap extraction (no statistic): ZL3b has 627 lines with a drawing mark (758 `<->`, 6 `<~>`). 626 lines align word-for-word with `data/eva_words.jsonl`. 751 gaps map onto junctions of `voynich_running` (10b). After the round-51/70 `@` rule, **748 gap junctions on 111 pages** remain. By section x Currier: herbal A 494, herbal B 157, biological B 58, pharmaceutical A 25, others 14. Most gaps lie late in the line (position bucket (min(k,4), min(n-k,4)): (4,4) 212, (4,2) 170, (4,3) 151, (4,1) 94). There are 30,025 ordinary within-line junctions and 3,283 round-51 breaks.
- The code `scripts86/common86.py` was written and its record counts were printed (above). No coupling, edge or control statistic was computed before this file.

## Data and junction types

- Voynich: `lib10.load_corpus("voynich_running", version="10b")` via `common51.voynich()` (35,070 tokens).
- **Gap junctions:** from ZL3b-n (`ledger/sources/voynich_nu_transliterations/ZL3b-n.txt`). Per line, inline comments and markers are removed, `[a:b]` takes `a`, braces are removed, and `<->` / `<~>` are cut points. Words are split on `.` and `,`. A line is used only if its word count equals the `eva_words` count for that line. A gap after eva word k is a junction of the running corpus if eva words k and k+1 are both running tokens and adjacent in the line (via `wid`).
- **Ordinary within-line junctions (WL):** every other junction k (1 <= k < n) of a paragraph line.
- **Line breaks (BRK):** the round-51 breaks (`common51.breaks`).
- Every junction gives a record (A = words before, B = words after). A junction is dropped if either adjacent word has an `@` unit.

## Measures (round 70, raw S0)

- **G**: MI(last unit of A's last word, first unit of B's first word), log2.
- **P**: MI(penultimate unit of that last word, second unit of that first word); a one-unit word gives "_".
- **W**: share of junctions whose word pair (A last word, B first word) is attested as an ordinary within-line pair on another page. Leave-page-out; the table is built from WL junctions only.
- **Null:** B permuted among the records of the same set and the same page. Reported for every test: obs, null mean, sd, z, ratio, p (one-sided upper, p = (1 + #null >= obs) / (N + 1)).
- **Bifolium null** (robustness, Voynich only): the same with "page" replaced by bifolium (`lib78.bifolium_map`) for the permutation and for the leave-out of W.

## Matched references

- **WL reference:** for each gap junction, one WL junction from the same page and the same position bucket (min(k,4), min(n-k,4)). Fallback order: same page any bucket, then same section x Currier and same bucket. Sampled without replacement. 10 draws; for each, the same test with its own within-page null. The mean and sd of z are reported. This is the size the gap coupling should have if gaps are ordinary junctions.
- **BRK reference:** for each gap junction, one break from the same page (fallback same section x Currier), without replacement; 10 draws, as above.
- **Same-line reference** (secondary): WL junctions taken only from the gap lines themselves, matched as above.

## Difference tests

- **D_wl ("gap weaker than within-line"):** pair each gap junction with its matched WL junction from draw 0. Excess = obs - mean of the within-page null (40 permutations), per set and measure. d = excess(WL set) - excess(gap set). Null: the labels within each pair are swapped with probability 1/2 (Voynich 500 swaps, seeded controls 100). One-sided p for d > 0.
- **D_brk ("gap stronger than break"):** the same with the matched breaks; d = excess(gap) - excess(BRK). Reported, not part of the classification.

## Edge features

A leave-page-out log-likelihood score per word is trained on all paragraph lines with at least 2 words:
- start score s(w) = log P(first unit | line-first word of a non-paragraph-initial line) / P(first unit | middle word);
- end score e(w) = log P(last unit | line-last word) / P(last unit | middle word).

Middle words are positions 2..n-1, excluding the two words next to any gap. Add-0.5 smoothing; the counts of the word's own page are left out.

- **START:** mean s over the first words after each gap. **END:** mean e over the last words before each gap. Null: matched middle words. For each gap, a word at the same 0-based position is taken from another line of the same page that is not next to a gap. Fallbacks: same page any middle position, then same section x Currier. 2,000 draws; one-sided upper p.
- **Edge index EI** = (T - null mean) / (T_ref - null mean). T_ref is the mean score of the gap lines' own line-first words (START) or line-last words (END). EI is 0 for mid-line forms and 1 for line-edge forms.
- **ALT** (secondary, one-sided lower): the rate at which the first unit after the gap equals the first unit of the line, against matched middle words and the first unit of their own lines. Reported with ratio and z.
- Descriptive shares: first unit in {s, d, t, o, sh, ch, qo, p, f, k, y} after the gap vs line-first vs matched middle words; last unit m / g before the gap vs line-final vs middle.

## Classification of one corpus (the same rule for Voynich and every control)

At alpha 0.05:
- coupled = any of gap G/P/W is Holm-significant (Holm over 3).
- weaker = any of D_wl G/P/W is Holm-significant (Holm over 3).
- edge = START or END is Holm-significant (Holm over 2).

| label | rule |
|---|---|
| OPEN | coupled, not weaker, no edge |
| OPEN-MARKED | coupled, not weaker, edge |
| PARTIAL | coupled and weaker |
| CLOSED | not coupled, weaker, edge |
| CLOSED-UNMARKED | not coupled, weaker, no edge |
| INDETERMINATE | not coupled, not weaker |

## Controls (30 seeds each; seeded runs use 200 permutations with Gaussian p, 5 reference draws, 100 swaps x 30 permutations, 500 edge draws)

Prose is laid on the Voynich running layout: the same pages, lines, words per line, paragraphs and the same gap positions, with units = letters. Three texts: Latin Bede (natural word stream), German *Herbarium* 1485 and Italian *Della Pittura* (Gaskell-Bowern, `common51.real_text` streams). Round-70 edge rules are applied at line edges, with their FIT-calibrated rates (r_ls 0.399, r_le 0.227, prefixes d/o/s/h/t, markers M/G, alternation 0.44). Generators:

| control | layout fill | rules at gaps | must read |
|---|---|---|---|
| NAT (instrument) | running text across lines and gaps | no | OPEN or OPEN-MARKED (coupled) in >= 80% of seeds |
| LINE (line composer) | each line an independent contiguous run; gaps are ordinary junctions | no | OPEN in >= 80% |
| SEG (segment composer) | each segment (line cut at its gaps) an independent run | yes (LS/ALT after, LE before) | CLOSED in >= 80% |
| SEGNR | as SEG | no | descriptive (expected CLOSED-UNMARKED) |
| LINEGR | as LINE | yes | descriptive (expected OPEN-MARKED) |

A gate passes if at least 2 of the 3 texts meet it. Voynich-based controls:

| control | construction | must read |
|---|---|---|
| VSEG (positive, segment composer on Voynich words) | every segment after a gap is replaced by the first words of another non-paragraph-initial line of the same page (fallback same section x Currier) | CLOSED in >= 80% of seeds |
| VNEG (negative) | real gap junctions removed from all pools; as many ordinary junctions (same page and bucket) labelled "gap" | weaker in <= 10% of seeds and edge in <= 10% |
| VSHUF (negative) | words shuffled within page (`lib10.shuffle_tokens`), real gap positions | coupled in <= 10% of seeds |

There is no local real text with line-internal illustration gaps marked at line level. The Gaskell-Bowern herbals carry line breaks but no figure positions, and the EEBO-TCP files carry no line breaks. This is stated as a limit, and the planted controls above stand in.

**Gate logic.** If NAT, LINE, SEG or VSEG fails, the Voynich reading is "inconclusive (instrument)" and its numbers are descriptive. If VNEG fails on weaker (or edge), D_wl (or the edge family) is dropped from the Voynich classification and named. If VSHUF fails, the coupling family is reported as unreliable.

## Voynich tests and decision

Full corpus, page null: gap test (2,000 permutations, seed 8601), 10 WL and 10 BRK reference draws, D_wl and D_brk (500 swaps x 40 permutations), same-line reference, edge tests (2,000 draws). Bifolium null: gap test and references.

**Verdict:**

| label | reading |
|---|---|
| OPEN | the line is the unit: the closure of K42 is a property of the written line, not of interruptions in the writing |
| CLOSED | the run of writing is the unit |
| OPEN-MARKED | dependence runs across gaps, but gap edges carry line-edge forms |
| PARTIAL | dependence is reduced at gaps but present; the ratio z_gap / z_WL is reported |
| CLOSED-UNMARKED, INDETERMINATE | stated as such |

The bifolium null must agree on "coupled"; if it does not, the label is "unresolved (null-dependent)". The ratio z_gap / mean z_WL for G, P, W is reported beside the label (issue's expectation: G z about +15 at n about 627 if open, about 0 if closed).

**Cells** (section x Currier with at least 100 gap junctions: herbal A, herbal B): gap G/P/W, matched WL and BRK (one draw), and START/END, with Holm over cells x 5 (G, P, W, START, END). A cell whose coupling or edge reading differs from the full corpus is reported as a cell exception.

## Outputs

`scripts86/common86.py` (library), `861_voynich.py`, `862_controls.py`, `863_verdict.py`; results in `results86/` (new files only). Report `scripts86/REPORT86_GAP_CLOSURE.md`. CPU only, at most 2 processes, `nice -n 10`. No network calls.
