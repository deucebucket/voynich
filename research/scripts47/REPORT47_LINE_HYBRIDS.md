# Round 47: line-end mechanics and hybrid simulators with line rules

Preregistration: `scripts47/PREREG47_LINE_HYBRIDS.md` (PR #228, merged before any measurement). Code: `scripts47/` (`common47.py`, `sim47.py`, `471_lineend.py`, `472_run.py`, `473_score.py`). Outputs: `results47/` (`lineend.json`, `image_lines.json`, `fingerprints.jsonl`, `splits.jsonl`, `scores.json`, `tables.md`, `run_log.txt`). Refs #155, #188, #181. Follows round 37 (`scripts37/REPORT37_SIMULATORS.md`).

No decipherment is claimed and no meanings are assigned. "Reproduces" means a simulator's mean lands within 2 combined sd of the Voynich value (round-37 rule). It does not mean the manuscript was made that way.

## Verdict

1. **The line-final -m/-g class is not tied to space at the power we have.** Lines ending in m or g do stop closer to the right edge than other lines: mean gap 4.9 glyph widths, against 7.8 for other endings and 9.5 for -y. Once each line is compared only with lines on its own page, the difference is not significant (z -1.58, p 0.12). The planted-effect power control detects an odds ratio of 2 in 81.5% of plants, so it passes. The text fullness test is also null: the line was not fuller before an m/g word (z +1.36, p 0.17). Its margin-rule positive control reaches z +15.5, while the positional-marker and plain controls are null. By the preregistered rule this is "not tied to space". The direction matches a weak space effect, and that weak effect is not excluded.
2. **Line-final m words are not shortened forms of mid-line words.** They are not shorter than m words in mid-line. The length ratio, line-final over mid-line, is 1.04 for m/g words and 1.04 for other words (difference 0.003, CI -0.06 to 0.06). Their stems have full forms (X-aiin, -ain, -ar, -al) in mid-line *less* often than mid-line m words do (0.84 against 0.90, CI of the difference -0.11 to -0.01). That is the opposite of the prediction. Words ending in -r and -l are rarer at the line end (ratios 0.57 and 0.71, CIs below 1). Words ending in -n, the closest match to m, are not depleted (0.89, CI 0.79-1.02). The rule needs both legs, so: "not shown".
3. **Line-first words are longer (ratio 1.087, z +11.3), but they are not marked by gallows** (share 9.4% against 8.7% in mid-line, z -0.5). A plain word-wrapping scribe produces the same length effect: a long word that does not fit is carried to the next line. The simulated plain-wrap scribe on Bede gives 1.26, and the 1485 Herbarium print gives 1.20. The length effect alone therefore does not show a line-start rule. Lines that start with a gallows are not set out into the margin in the images (z -0.5).
4. **Part B: line rules buy only the line-final metrics.** The best hybrid is **`grille_cell_EO`** (round-37 grille per section x Currier cell, plus margin abbreviation and a line-start opener). It reproduces **12 of 23** metrics against 9 for its base, or 9 of 20 without the weak M14, M15 and M19. Three of round 37's eight never-reproduced metrics now fall: line-final enriched words (M10: 15.4 against 15), the line-final word-end class (M23) and the first-word slot constraint (M18: 1.017 against 1.034). `t9_bede_EO` also reproduces line-first distinctiveness (M21). **Still reproduced by no hybrid:** line-initial enriched words (M11; at most 2.1 against 17), line-last distinctiveness (M22; every hybrid is too strong, 0.15-0.67 against 0.065), and the qo/o and ch/sh twin density (M12, M13; best 0.44/0.20 against 0.54/0.25). The 15b distance is also still unreproduced (best 1.73 against tau 1.09).
5. **Margin abbreviation is the wrong line-end mechanism for Voynich, and a positional marker fits better.** In every simulator the margin rule (E) shortens far too many line-final words. The share of lines ending in m/g is 0.39-0.99 against 0.19. The fullness gap is about 0.19 against 0.019 (X1 z -9 to -14). Line-final words become shorter, length ratio 0.70-0.77 against 0.98 (X3 z +5 to +30). The marker rule (M, same rate, independent of space) reproduces X1 and X3 (`gsc_MO`: X1 z 1.5, X3 z -1.5). Both rules reproduce M23. So the round-37 gap is closed by "a word-end class placed at the line end". Abbreviating because the line is full does not close it, which agrees with Part A.
6. **G3-style separability passes and the positive control passes.** On held-out seeds, the base family is classified correctly 100% of the time and the line rule 100% (setting accuracy 0.95; the only errors are between `gsc_EO` and `gsc_EO_t2`). Planted targets: own setting first in 15 of 16, and 16 of 16 reproduce at least 19 of 23 metrics (pass). The Voynich fingerprint was recomputed with the round-37 code and matches round 37 exactly (max difference 0.0).

## Part A: line-end mechanics

Eligible lines: paragraph text, at least 3 words, not the last line of the paragraph, no @ glyph in the last word. Of 4,130 lines, 3,337 are eligible. Classes are set by the last unit of the last word: G = m or g, Y = y, O = any other.

### A1 image gap (round-22 line boxes, 90 pages)

1,028 eligible lines have boxes. 802 remain after excluding lines indented more than 3 glyph widths (G 132, Y 282, O 388). The gap is measured in glyph widths: (page right edge E, the 90th percentile of x1) minus the line's x1, divided by the line's mean glyph width.

| measure | G mean | Y mean | O mean | G - O | within-page null mean (sd) | z | p |
|---|---|---|---|---|---|---|---|
| gap after last word, page edge | 4.87 | 9.46 | 7.80 | -2.94 | -1.42 (0.96) | -1.58 | 0.12 |
| gap, local edge (neighbour lines) | 1.91 | 3.34 | 3.20 | -1.29 | -0.32 (0.62) | -1.58 | 0.12 |
| room before last word (secondary) | 8.94 | 13.35 | 12.06 | -3.12 | -1.36 (0.96) | -1.84 | 0.07 |

- Gap by last unit: m 4.7 (n 107), g 5.7 (25), n 6.4 (165), r 8.7, d 8.7, l 9.3, y 9.5, s 10.1.
- G share by gap third (fullest first): 0.19, 0.19, 0.11.
- The null mean is not 0 (-1.42). G lines are more common on pages whose lines run close to the edge, so about half of the raw G - O difference comes from which page a line is on, not from where it sits on its page. Within pages, what remains is z -1.58.
- **Power control:** labels planted with P(G) rising with fullness (odds ratio 2.0 between the fullest and emptiest thirds, G share kept at 0.165), 200 plants with 500 permutations each: z <= -2 in 81.5% (mean z -2.75). Pass (>= 80%). An effect as strong as the planted one would therefore probably have been seen. A weaker one would not.

### A2 text fullness (all pages)

pre = length of the line before its last word (units plus spaces) / the page median line length.

| corpus | pre(G) | pre(O) | G - O | null mean (sd) | z | expected |
|---|---|---|---|---|---|---|
| Voynich | 0.926 | 0.907 | 0.019 | 0.008 (0.008) | +1.36 | space: z >= 2 |
| P+ shuffled Voynich + margin rule | | | | | +15.54 | z >= 2 (pass) |
| PM shuffled + positional rule (same rate 0.31) | | | | | -0.88 | abs(z) < 2 (pass) |
| P0 shuffled Voynich | | | | | +0.57 | abs(z) < 2 (pass) |

G share by fullness third (emptiest first): 0.15, 0.23, 0.20. The pattern is not monotonic.

### A3 last-word length

| | line-final / line-middle length | n final, n mid |
|---|---|---|
| G words (m/g) | 1.042 (4.14 / 3.97) | 647, 241 |
| O words | 1.039 (4.19 / 4.03) | |
| difference | 0.003, 95% CI -0.056 to 0.064 | |

The margin-rule control P+ gives -0.074 (CI -0.117 to -0.027), so a shortening rule is detectable. PM gives -0.09, because the rewrite itself is shorter. Voynich line-final m/g words are as long as mid-line ones.

### A4 abbreviated-form partners and full-form depletion

| corpus | PR_LF | PR_MID | diff (95% CI) | -n end ratio (CI) | -r ratio (CI) | -l ratio (CI) |
|---|---|---|---|---|---|---|
| Voynich | 0.837 (n 564) | 0.900 (n 220) | -0.063 (-0.114, -0.014) | 0.89 (0.79, 1.02) | 0.57 (0.51, 0.64) | 0.71 (0.63, 0.79) |
| P+ | | | +0.056 (0.019, 0.091) | 0.68 | 0.74 | 0.65 |
| PM | | | +0.061 (0.026, 0.094) | 0.67 | 0.73 | 0.61 |
| P0 | | | +0.027 (-0.057, 0.104) | 0.99 | 1.08 | 0.94 |

The test detects rewriting of ordinary words into X-m at the line end (P+ and PM). It cannot tell space from position (stated in the prereg). Voynich goes the other way on partners. Its commonest line-final m words (am 53, dam 50, otam 26, qokam 21, okam 18, om 14) all have frequent X-aiin, X-ain, X-ar and X-al forms in mid-line. Mid-line m words have such partners even more often. The -r and -l depletion at the line end is real, but -n, the form closest to m, is not depleted.

### A5 line-initial words

| statistic | first word (non-paragraph lines) | line-middle | within-line permutation null | z |
|---|---|---|---|---|
| length ratio first/middle | 1.087 | 1 | 1.006 | **+11.3** |
| gallows/bench-gallows first-unit share | 9.35% | 8.68% | diff null 0.009 | -0.47 |

Image: lines whose first word starts with a gallows have an indentation difference of -0.34 glyph widths (z -0.49, n 84). They are not outdented.

### Line-end controls

| text | abbreviated tokens at line end / mid-line | fullness before an abbreviated last word | last-word length ratio | first-word length ratio |
|---|---|---|---|---|
| German Herbarium (1485 print, 1,706 lines) | 0.016 / 0.020 (0.81; 27 at line end) | z +0.98 | 1.00 | 1.20 |
| Simulated scribe S+ (Bede, abbreviates at the margin) | 0.45 / 0 | z +39.0 | 0.99 | 1.06 |
| Simulated scribe S0 (Bede, plain wrap) | - | - | 1.06 | 1.26 |

The Herbarium's few marked abbreviations (d, dz, od and nasal-bar vowels) are not concentrated at the line end. This print does not show the margin behaviour either, so it is a weak control, and the abbreviation set is small. The simulated scribe shows what space-driven abbreviation looks like: a strong fullness signal. Both scribes, and the print, have longer line-first words.

## Part B: hybrids with line rules

Sixteen hybrids, each with 10 seeds plus a seed-10 target. They are scored with the round-37 fingerprint (M1-M23, 15b distance) plus four text-only line metrics: X1 fullness, X2 G share, X3 last/middle length, X4 first/middle length. The Voynich M1-M23 values and their split sd come from `results37/`. The X split sd is computed here on the same 20 page-halves. Rules: E margin abbreviation, M positional line-end marker at E's rate, O line-start opener, W within-line self-citation, GSC grille vocabulary + self-citation copying, P paragraph-opener gallows.

| rank | setting | rule | M1-M23 (of 23) | excl. M14/15/19 (of 20) | r37 unreproduced-8 | X1-X4 (of 4) | D | 15b D | E/M rate |
|---|---|---|---|---|---|---|---|---|---|
| 1 | grille_cell_EO | EO | **12** | 9 | 3 | 1 | 5.70 | 19.32 | 0.44 |
| 2 | grille_cell_E | E | 11 | 8 | 2 | 0 | 6.30 | 21.27 | 0.43 |
| 3 | t9_bede_EO | EO | 10 | 8 | **4** | 0 | 6.46 | 1.89 | 0.99 |
| 4 | grille_R40_cell (r37 base) | none | 9 | 6 | 0 | 2 | 6.86 | 23.13 | - |
| 5 | abbr_heavy (r37 base) | none | 8 | 5 | 0 | 2 | 6.78 | 2.07 | - |
| 6 | abbr_heavy_E | E | 7 | 5 | 1 | 0 | 6.71 | 2.08 | 0.70 |
| 7 | t9_bede_E | E | 7 | 5 | 2 | 0 | 6.84 | 1.90 | 0.99 |
| 8 | abbr_heavy_EO | EO | 6 | 4 | 1 | 1 | 6.45 | 2.11 | 0.71 |
| 9 | t9_bede (r37 base) | none | 6 | 3 | 0 | 2 | 6.79 | 1.96 | - |
| 10 | gsc_P_EO | P+EO | 5 | 5 | 2 | 1 | **4.98** | 1.73 | 0.52 |
| 11 | gsc_EO | EO | 5 | 5 | 2 | 1 | 5.48 | 1.75 | 0.49 |
| 12 | sc_k3_EO | EO | 5 | 5 | 2 | 1 | 6.45 | 2.09 | 0.51 |
| 13 | sc_k3_E | E | 5 | 5 | 2 | 0 | 6.66 | 2.05 | 0.50 |
| 14 | sc_k3 (r37 base) | none | 5 | 4 | 0 | 1 | 6.80 | 2.03 | - |
| 15 | gsc_EO_t2 | EO, tol 2 | 4 | 4 | 2 | 1 | 5.18 | 1.73 | 0.39 |
| 16 | gsc_MO | MO | 4 | 4 | 1 | **3** | 5.45 | 1.78 | 0.50 |
| 17 | gsc | none | 4 | 3 | 0 | 2 | 6.54 | 1.78 | - |
| 18 | sc_within | W | 4 | 3 | 0 | 2 | 7.46 | 2.33 | - |
| 19 | sc_within_EO | W+EO | 3 | 3 | 1 | 1 | 7.31 | 2.29 | 0.50 |
| 20 | sc_k3_MO | MO | 2 | 2 | 1 | 1 | 6.36 | 2.11 | 0.51 |

All 27 metrics for every setting: `results47/tables.md`.

### The eight metrics no round-37 setting reproduced

| metric | Voynich | reproduced now by | closest value |
|---|---|---|---|
| M10 line-final enriched words | 15 | 9 hybrids (every E rule except the abbreviation and within-line ones) | grille_cell_EO 15.4 (z -0.2) |
| M11 line-initial enriched words | 17 | none | 2.1 (sc_k3_MO) |
| M12 qo/o twin pair share | 0.535 | none | 0.444 (gsc_EO, z 3.6) |
| M13 ch/sh twin pair share | 0.252 | none | 0.204 (gsc_EO, z 3.4); gsc_MO 0.197, z 2.0 just fails |
| M18 slot constraint P1 | 1.034 | t9_bede_EO, grille_cell_EO | 1.060 / 1.017 |
| M21 line-first distinctiveness | 0.141 | t9_bede_EO | 0.154 (z -0.4) |
| M22 line-last distinctiveness | 0.065 | none | all too high, 0.15 to 0.67 |
| M23 line-final word-end class | 27.8 | 14 hybrids (every E and M rule) | gsc_EO 27.8 (z 0.0) |

Reading the marks with care:
- **M23 for the grille and T9 hybrids rests on a huge seed spread.** The class ratio there is in the hundreds to tens of thousands (grille_cell_EO mean 878, t9_bede_EO 24,496), because those bases almost never end a mid-line word in m or g. The |z| <= 2 comes from the spread, as M14-M17 did in round 37. The self-citation and GSC hybrids reproduce M23 at the right size (20 to 31 against 27.8).
- **The E rule's rate is far too high everywhere** (39-99% of lines against Voynich's 19% ending in m or g). t9_bede_EO's line metrics come at the cost of abbreviating 99% of line ends, and its X2 is z -85.
- **The opener rule (O) reproduces X4 (line-first length) in almost every setting.** It does not create line-initial enriched words (M11): the openers spread over many units, while Voynich concentrates on specific word types.
- **Within-line self-citation (W) is worse than across-line copying** (`sc_within` 4 against `sc_k3` 5; D 7.46 against 6.80).
- **Grille plus self-citation (GSC) has the lowest D** (`gsc_P_EO` 4.98) and the lowest 15b distance (1.73), but it reproduces fewer metrics outright. It keeps self-citation's twin and doubling behaviour without the grille's tiny vocabulary, and it still fails h2 (3.4-3.5 against 2.61).

### G3-style separability

Nearest setting centroid on standardized M1-M23 + X1-X4, train seeds 0-6, test 7-9, over 16 hybrids and 4 regenerated round-37 bases (60 test corpora).

| true \ pred | F1 | F2 | F3 | F4 | GSC |
|---|---|---|---|---|---|
| F1 | 9 | 0 | 0 | 0 | 0 |
| F2 | 0 | 9 | 0 | 0 | 0 |
| F3 | 0 | 0 | 18 | 0 | 0 |
| F4 | 0 | 0 | 0 | 9 | 0 |
| GSC | 0 | 0 | 0 | 0 | 15 |

Family accuracy 1.00 (pass, >= 0.80), line-rule accuracy 1.00, setting accuracy 0.95 (errors: gsc_EO_t2 -> gsc_EO 2, gsc_EO -> gsc_EO_t2 1). Voynich's nearest centroid is `gsc_P_EO` (a resemblance only, not a G4 result).

## Controls

- **Voynich fingerprint check:** recomputed with `common37.fingerprint`, it equals round 37's (max absolute difference 0.0).
- **Within-page shuffled Voynich** (round-37 seeds) on the added metrics: it reproduces X1 fullness (0.001) and X3 last-word length (0.99). Both are near-null in Voynich as well, so they do not separate word order from vocabulary; the report does not lean on them. It fails X2 (0.03 against 0.19) and X4 (0.986 against 1.07), as a position effect should.
- **Part A controls:** the A1 power control passes (81.5%). A2's P+ passes and PM and P0 behave as expected. A3 and A4 detect planted rewriting in P+ and PM, and P0 is null. The simulated scribe S+ shows the space signature (z +39).
- **Positive control (Part B):** own setting first in 15 of 16, >= 19 of 23 reproduced in 16 of 16 (pass; the one rank miss is gsc_EO_t2, second behind gsc_EO).

## Limits

- Line boxes exist for 90 pages (802 usable lines). The "right edge" is a page percentile, and lines that run around drawings are only partly handled by the indentation exclusion and the local edge. Glyph width is a per-line average.
- A1 rules out an effect as strong as the planted one (odds ratio 2), not a weaker space influence. The direction of A1 and A2 fits a weak one.
- The A4 partner test cannot separate abbreviation at the margin from a positional rewrite. The prereg says so, and the space question rests on A1 and A2.
- The Herbarium is a German print, not a Latin manuscript, and it has few marked abbreviations. No local Latin manuscript transcription keeps its line breaks.
- The hybrids were built with knowledge of the target (the m:g ratio, line-initial units, Voynich line lengths). "Reproduces" means "can be made to reproduce". The E rule's tolerance was not tuned to Voynich's 19% line-end rate, as preregistered. A tuned rate would change X2, not the fullness signature that distinguishes E from M.
- Ten seeds per setting. Wide seed spread makes |z| <= 2 easy (M23 for grille and T9).
- No meanings are assigned.

## Deviations (2026-11-21)

- **D1.** The A1 power control used 500 permutations per plant. The prereg fixed 2,000 for the main tests and no count for the plants.
- **D2.** The class split uses lines with complete boxes only. 226 eligible boxed lines indented by more than 3 glyph widths were dropped before testing, as preregistered.
- **D3.** The Herbarium abbreviation list was applied as written. `vn`, `vñ` and `wz` do not occur, so the set is in effect d, dz, od and the nasal-bar vowels.
