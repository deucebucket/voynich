# Round 70: carry-over across the line break after stripping the line edges (issue #288)

Preregistered in `scripts70/PREREG70_EDGE_STRIPPED.md` (PR #300, merged before any round-70 number). Scripts `scripts70/701_edge_stripped.py`, `702_controls.py`, `703_verdict.py`; results `results70/` (`voynich.json`, `prose_natural.json`, `controls.json`, `verdict.json`, `tables.md`). No meanings are assigned. Results are numbers against controls.

## Verdict

**The closed-line finding survives the attempt to falsify it. By the preregistered rule, closure holds.** Every control gate passed. In prose, Voynich-rate edge rules hide most of the glyph carry-over across the break, and stripping the edges brings it back in 30 of 30 seeds for every text. Stripping creates no carry-over in either closed-line generator or in shuffled Voynich. In the Voynich, none of the 15 stripped tests comes near significance: the smallest Holm-adjusted p is 0.37 on the full corpus, 1.00 on the EVAL half and 0.135 over the 6 section x Currier cells x 15 tests. Inside lines, the same operations at the same n give z +8 to +36. The ratio of break z to within-line z is about 0.0 in the Voynich, against about 0.6 to 1.2 in running prose.

Whole-word association across the break (W) settles it more simply. Prose keeps a large word-pair carry-over across the break even with the Voynich-rate edge rules applied (raw S0 W z +22 to +31; Coloquios +7). The rules alter at most the first and last glyph, so word identity still carries across. The Voynich has W z -0.07 at the raw break and stays between -0.3 and +0.1 after every adjacent-pair stripping, against +8 to +12 inside the line. Edge rules of the size the Voynich actually shows cannot turn running text into the observed closure.

## Controls (all pass)

| gate | rule (prereg) | result |
|---|---|---|
| C1 instrument (natural prose) | 4 of 5 main texts with a Holm-significant raw test | 5 of 5 (and Coloquios). Raw S0 G z: Bede +6.8, Dante +29.4, Herbarium 1485 +5.3, Pittura +5.8, Pliny-3303 +3.8, Coloquios +4.4; S0 W z +34 to +50 (Coloquios +13) |
| C2 masking | median S0 G z with rules at most half the natural value | 5 of 5 (Bede 6.8 -> 2.1, Dante 29.4 -> 10.6, Herbarium 5.3 -> 1.8, Pittura 5.8 -> 2.4, Pliny 3.8 -> 1.2; Coloquios 4.4 -> 0.8) |
| C2 recovery | at least 80% of seeds with a Holm-significant stripped test | 5 of 5 at 100% (Coloquios 100%). Prefix stripping lifts G (for example Herbarium Sc G +4.0 against raw +1.8) and W stays high (+24 to +38) |
| C3 closed-line Voynich (non-first lines of each paragraph reordered) | at most 10% of seeds with any Holm-significant test, all medians within +-1 | 10% (3 of 30, at the limit), medians -0.4 to +0.7 |
| C4 closed-line prose generator + edge rules | same | 0%, medians -0.4 to +0.3 |
| C5 shuffled Voynich (within page) | same | 3%, medians -0.2 to +0.4 |

Edge-rule rates were calibrated on the Voynich FIT half (107 pages, section-stratified alternate split): line-start rewrite rate (total-variation distance of first units, line-first vs line-middle) r_ls 0.399; line-end rate r_le 0.227; prefix weights d 0.30, o 0.30, s 0.20, sh(h) 0.11, t 0.09; marker m:g 0.86:0.14; lag-1 same-first-glyph ratio 0.56, so alternation probability 0.44.

## Voynich tables

Full corpus (n 3,283 breaks) and EVAL half (n 1,580). The within-line reference is mean z (sd) over 10 equal-n per-page draws of within-line junctions with the same operation.

| op | G z | P z | W z | G within-line z | P within | W within | Holm min | EVAL G | EVAL P | EVAL W |
|---|---|---|---|---|---|---|---|---|---|---|
| S0 raw | +0.02 | -0.31 | -0.07 | +36.3 (2.6) | +11.8 (1.8) | +11.6 (1.0) | (not in family) | +0.25 | -0.05 | -0.93 |
| Sa prefix s/d/t/o/sh stripped | -0.01 | -1.24 | -0.02 | +18.2 (2.0) | +9.5 (1.4) | +8.3 (1.0) | 1.00 | +0.15 | -0.74 | -0.16 |
| Sb final m/g stripped | +0.44 | +0.66 | -0.29 | +36.4 (2.1) | +11.8 (1.6) | +11.6 (1.0) | 1.00 | +1.26 | -0.57 | -1.05 |
| Sb2 m/g-final word dropped | -1.21 | +0.06 | -0.00 | +36.0 (2.3) | +12.4 (2.1) | +11.7 (1.4) | 1.00 | +0.71 | -0.33 | -1.16 |
| Sc both | -0.08 | -1.33 | +0.11 | +18.1 (1.9) | +9.4 (1.4) | +8.3 (1.0) | 1.00 | +0.27 | -2.50 | -0.40 |
| Sd first and last words dropped | -0.38 | +0.48 | +2.01 (p 0.024) | +0.2 (0.7) | +1.1 (0.9) | +0.7 (0.9) | 0.37 | -0.03 | +0.85 | +1.21 |

G = last unit -> first unit MI; P = penultimate -> second unit MI; W = share of pairs attested as a within-line pair on another page. Null: B permuted within page, 2,000 permutations.

Per section x Currier cell (selected columns; full table in `results70/tables.md`):

| cell | n | S0 G | Sa G | Sc G | Sc P | Sc W | Sd W | largest stripped z |
|---|---|---|---|---|---|---|---|---|
| herbal A | 997 | -0.7 | +0.9 | +1.6 | +1.3 | +1.1 | +2.5 | +2.5 (Sd W) |
| stars B | 790 | -0.5 | -0.0 | -1.4 | -1.1 | -0.4 | -0.9 | +0.7 |
| biological B | 636 | +1.0 | -0.3 | -0.5 | -0.3 | +1.0 | +1.1 | +2.7 (Sb2 P) |
| herbal B | 307 | +1.5 | -0.3 | +0.2 | -1.4 | -0.8 | +1.2 | +1.9 (Sd P) |
| pharmaceutical A | 177 | -0.7 | +0.4 | +1.0 | +0.8 | -0.7 | +0.3 | +1.0 |
| text-only B | 170 | +2.7 | +0.1 | +0.0 | -0.2 | -2.0 | +0.5 | +3.3 (Sb G) |

Holm over cells x 15: smallest adjusted p 0.135 (no cell exception). Cells under 150 breaks (stars A 72, cosmological 55 + 25, astronomical 29, text-only A 21) were not tested.

Running prose for comparison (break z, within-line z in brackets). Sc G: Bede +5.0 (+3.6), Dante +18.4 (+18.6), Herbarium +7.0 (+6.0), Pittura +5.4 (+7.1), Pliny +4.1 (+6.3). Sc W: +33.5 (+31.6), +35.2 (+35.0), +40.4 (+35.3), +35.0 (+36.0), +48.0 (+39.6). In prose, dependence across a line break is the same size as inside the line.

## Notes

- The only nominal stripped signal in the Voynich is Sd W (word 2 from the end vs word 2 of the next line, z +2.01, raw p 0.024). It is not Holm-significant (0.37) and does not replicate on EVAL (+1.21). It is also larger than the within-line value at the same lag (+0.7), so it does not look like running text. If real, it fits the known vertical neighbour effects (round 51 C3 copy z +2.2, round 3 vertical one-edit enrichment): lines know about their neighbours without continuing them.
- Text-only B shows S0 G +2.7 and Sb G +3.3 at n 170, before Holm over 90 tests. It is exploratory only.
- Sd is weak in prose too (distance-3 glyph pairs carry little; W +2 to +15), so Sd contributes mainly through W.
- C3 sits exactly at its 10% limit (3 of 30 seeds). The rule passes, but with no margin.

## Limits

- The synthetic edge rules are one model of an edge rewrite: half prepend and half overwrite, at Voynich FIT rates. A rewrite that replaced whole edge words with content unrelated to the text would mask W too, but that is a line-composed text by another name, not running text with decorated edges.
- Prefixes in the prose control are ordinary letters (s, d, t, o, h), so stripping also removes natural initials, as it does in the Voynich. The markers are separate symbols (M, G), because Voynich m/g are mostly line-final.
- Pliny and Pittura use edition line breaks. The Herbarium (1485) and Coloquios (1563) are prints. No scribal Latin or Italian manuscript with its own line breaks is available locally.
- W depends on the vocabulary's repetitiveness. Voynich W is +8 to +12 inside lines against +31 to +41 in prose, so ratios (break/within) are compared, not raw z.
- The within-line reference used 500 permutations per draw (the tests used 2,000). The prereg fixed the number of draws (10), not the permutations.
- Corpus 10b running text only. Labels are not included.

## Deviations

None from the preregistered tests or criteria. The per-cell table in `tables.md` shows cell ids with a space instead of `|` (display only).
