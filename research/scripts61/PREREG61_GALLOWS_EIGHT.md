> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 61 preregistration: is the one-legged gallows an "8" (EVA d) on a staff with a bar? (issues #181, #169)

Written and merged before any remainder-to-master distance, crossing call or variant count was computed. Only crop extraction code paths from rounds 28/30 were read and a handful of raw crops were looked at to understand the shapes (f66r column m08, m15, m16; 48 p, 24 f, 48 k crops from `results28/gallows_crops.npz`). No meaning is assigned to any glyph. EVA letters are names for shapes.

## Owner's words (verbatim)

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner: [project hypothesis, see Research Questions in the ledger]

Context: in the f66r margin column (`data56/objects` f66r_m08, m15, m16 = ZL `f` at column lines 23, 30, 31; round 28, `scripts28/REPORT28_GALLOWS_VARIANTS.md`) the one-legged gallows `f` looks like an 8 (EVA `d`, `results30/v2/glyphs/d.svg`) laid on a stem with a crossbar. The v2 masters `f_flatbar`, `f_hook`, `p_flatbar`, `p_hook` show a loop that twists across the stem like a leaning 8.

## Hypothesis (composite sign, #181 / #169)

H: the one-legged gallows `f` and `p` (and the flat-bar forms in particular) are built as an 8-shaped `d` sign + a staff (the vertical stem) + a bar or hook on the left.

Three tests: (1) shape: remove the staff and the bar, is what is left a `d`? (2) ductus: at the stem/loop crossing, which stroke lies on top? (3) text: does the text treat `f`/`p` as related to `d`?

## 1. Shape decomposition

### Material

- **Gallows crops.** Every round-28 record (`results28/gallows_meta.json`) with unit `f`, `p` (all 100 + 300), and for the comparison group `k`, `t`: a seeded random sample of 600 each (seed 6101). Each record is re-cut whole from the round-17 full-resolution darkness map with the round-30 function `crop_gallows` (`tools/glyphs/eva_font.py`: the tallest ink component meeting the aligned box plus pen-lifted loops above it, canvas with x-height 40 px) and cleaned with `clean_patch` (same file). Line geometry (`cy`, `xh`) from `results22/transcription_auto.json`. Records for which `crop_gallows` returns nothing are dropped and counted.
- **Masters (targets).** The v2 glyph SVGs `results30/v2/glyphs/*.svg` whose status in `results30/v2/glyph_table.json` is not `untraced`, rasterised with the round-45 rasteriser (`scripts45/lib45.py`). Excluded because they contain a gallows stem: `k t p f p_flatbar p_hook p_mixed f_flatbar f_hook t_flatbar t_hook lig_cth lig_ckh lig_cph lig_cfh f57v_l_over_d`. Kept: all other letters (including `d`, `o`, `a`, `y`, `s`, `e`, `q` ...), the traced @-codes, the f57v ring glyphs (`v`, `x`, `at169`-`at172`), `plume`, `lig_ch`, `lig_sh`. About 70 masters.
- **Null-script letters.** The round-27 letter pool of 35 scripts (`scripts27/271_shape_sheet.py` `script_pool`, cap 36, about 1,140 letters), re-rendered at 120 px. Only letters in which the stem rule below finds a stem are used.

### Fixed removal rule (skeleton/stroke based, scale-free)

On the binary mask M (glyph bounding-box height H, stroke half-width w = median of the distance transform on the Zhang-Suen skeleton):
1. **Stem candidates**: column groups whose ink coverage exceeds 0.6 over the lowest 40% of the glyph box (round-30 `_stem_cols`, the same rule the v2 parts were cut with). Groups wider than 3 stroke widths are not stems.
2. **Stem line**: for each candidate, the ink-run centre of each row in the lowest 40% is fitted by least squares, x = a + b y (slant allowed). The stem is followed upward along the line while ink lies within w + 1 px of it, with gaps up to 0.1 H allowed. A candidate is a **stem** if its traced length is at least 0.6 H. Every stem found is used (one for f/p, normally two for k/t). A crop with no stem is "no stem" and is excluded (counted per letter).
3. **Remove the staff**: erase all pixels within w + 1.5 px of each stem line, from the stem's top minus w down to the glyph bottom.
4. **Remove the bar/hook**: erase all ink left of the leftmost stem line minus (w + 1.5) px, at every row.
5. **Remainder**: drop components smaller than 0.005 H^2. If the remainder is under 0.02 H^2 it is "empty" and excluded (counted).
- Secondary variant "staff only": steps 1-3 and 5, bar kept.

### Metric

The round-45 combined distance, imported (not reimplemented) from `scripts45/451_shape_test.py`: round-27 shape term (Hu moments + symmetric skeleton chamfer on the 40-in-48 px normalised mask) plus the six-feature stroke-structure descriptor, D = 0.5 (D_shape + D_str), with the round-45 calibration constants (`results45/set_tests.json` `params`: m_hu, m_ch, s_k, m_str). Each master is taken in 8 orientations (4 rotations x mirror) and the minimum is used (`D8`).

Per remainder r: **S_d(r)** = fraction of the other masters m with D8(r, m) < D8(r, d). S_d = 0 means `d` is the nearest master; about 0.5 is a typical master. Same definition S_o, S_a, S_y, S_s for the specificity table.

### Tests

- **P1**: f/p remainders vs k/t remainders. Statistic mean S_d(f/p) - mean S_d(k/t); label permutation (B = 10,000, seed 6102), one-sided (f/p lower). Reported: observed, null mean, sd, z, ratio, p.
- **P2**: f/p remainders vs null-script letters with their stem removed by the same rule; the same statistic and permutation.
- Primary family {P1, P2}, Holm at 0.05.
- **Secondary** (own Holm family, reported, cannot rescue a failed primary): f only and p only vs k/t; **flat-bar** vs k/t and **hook** vs k/t, where flat-bar = round-28 eye label `bar` or v101 `u` (f), hook = eye label `hook` or v101 `w` (f); for p, v101 `g` vs `j` reported separately and not called flat/hook; **by hand**: f/p of hand h vs k/t of hand h for hands 1, 2, 3 (hand 5 if at least 10 f/p crops). The "staff only" variant of P1 and P2.
- **Descriptive**: the distribution of the nearest master for f/p, k/t and null remainders (top 10 each); mean S for d, o, a, y, s (is any shift d-specific or a generic loop effect?); the f66r column crops (m08, m15, m16, cut from the page image) through the same rule, shown and scored, not part of any test.

### Controls (must pass before a Voynich number is read)

- **Positive: synthetic composites.** 200 real `d` crops (aligned `d` records of `results30/work/aligned.json`, `crop_aligned` + `clean_patch`, seed 6103) are glued to a synthetic staff + bar: a straight stem (height U(2.2, 2.8) x-heights, slant U(-4, 4) degrees, width = the d crop's own stroke width), the `d` scaled U(0.9, 1.3) and placed in the upper part with its centre U(0.10, 0.60) d-widths to the right of the stem (so in most composites the 8 crosses the stem), plus a left element: half straight bars (length U(0.6, 1.1) x-heights, angle U(-15, 15) degrees), half hooks (a quarter- to half-circle arc of radius U(0.3, 0.5) x-heights ending left of the stem). The identical removal rule and metric are applied. **Pass** if (i) `d` is the nearest master for at least 40% of composites (chance about 1/70) and median S_d <= 0.10, and (ii) composites vs k/t remainders by the P1 statistic give p < 0.001. If either fails, test 1 is reported as **not interpretable**.
- **Specificity control**: 200 `o` composites built the same way; their median S_o must be lower than their median S_d (the method recovers what was glued, not "d" by default). Reported; if it fails, test 1 is not interpretable.
- **Negative**: real k/t remainders are the comparison group; their S_d distribution is also compared with the null-script letters (P1 vs P2 logic reversed), reported.
- Text controls (Bede, Dante, encrypted Latin, Timm, shuffled Voynich) do not apply to an image measurement; the comparison groups and permutation nulls stand in for them.

### Verdict rule, test 1

- **Supports d-composite at shape level**: P1 and P2 both pass Holm, controls pass, and `d` is the most frequent nearest master of the f/p remainders.
- **Not supported**: neither P1 nor P2 passes with controls passing.
- **Partial**: anything in between (stated which part).

## 2. Ductus at crossings

### Method (fixed)

At a crossing of two strokes A and B (crossing point c, local directions from the skeleton, stroke half-width w): darkness sampled along each centreline outside the crossing (distance 1.5 w to 3.5 w from c, both sides) gives L_A, L_B and a noise sd sigma; the overlap disc (radius w/2 at c) gives L_X. Model: with partly opaque ink the stroke on top sets the overlap darkness (L_X near L_top); with purely transmissive ink the overlap is darker than both and order is not recoverable. Call: top = argmin_i |L_X - L_i|; a call is made only if |L_A - L_B| >= 2 sigma and | |L_X - L_A| - |L_X - L_B| | >= 2 sigma; otherwise "undecided".

### Validation (must pass before any Voynich call is read)

- **Synthetic, known order**: 400 two-stroke crossings rendered at 8x page resolution (stroke darkness levels independently N(0.55, 0.12) clipped to [0.2, 0.95]; top-stroke opacity U(0.6, 1.0); angle between strokes U(30, 90) degrees), area-downsampled to page resolution with stroke width equal to the median Voynich stem width measured on the darkness maps, Gaussian blur sigma 0.7 px, plus Gaussian noise with the sd of vellum background in the darkness maps. Also at 4x page resolution (resolution sanity check). Also 400 purely transmissive crossings (expected: few calls, accuracy near 0.5).
- **Real Latin crossings, f116v**: crossings of the Latin-script hand on f116v (page image `library/manuscripts/voynich/source/0206-f116v.jpg`, darkness via `tools/glyphs/imageprep.darkness`), where `t` crossbars and `x` strokes are located by eye. Assumed order for `t`: crossbar written after the stem (crossbar on top), the ordinary ductus. If fewer than 8 such crossings are found, the real check is "not done".
- **Pass** (page resolution): synthetic accuracy among calls >= 0.80 with call rate >= 0.30, and (if done) the f116v `t` calls put the crossbar on top in >= 70% of calls with call rate >= 0.30.
- If validation fails: the crossing-order result is **"not measurable at this resolution"**, and the Voynich calls are not computed into any conclusion (they may be listed as uninterpretable numbers). Round 55 already stated the resolution does not allow reliable stroke order at crossings; this is a direct check of that statement.

### Voynich application (only if validation passes)

Crossings of the stem line with the remainder/left-element strokes in the f/p crops (re-cut from the darkness maps at full resolution, not the canvas). Reported: stem on top / loop on top / undecided, binomial 95% CI, by flat/hook and hand. "8 first, then staff" = staff on top.

### Continuity (descriptive)

Share of f/p crops whose loop crosses the stem (ink on both sides of the stem in the upper half, joined through the stem band) vs the same for k/t (between and outside the legs). Descriptive only.

## 3. Distribution: does the text treat f/p as related to d?

### Data

Corpus 10b `voynich_running` (`scripts10/lib10.py`, `version="10b"`), units with the split pch -> p ch, fch -> f ch, tch -> t ch, dch -> d ch, sch -> s ch, qo -> q o (as rounds 22/28). Gallows letters G = {k, t, p, f} (single units; the bench gallows cth ckh cph cfh are not counted as G).

### Statistic

For X in G: O_X = number of distinct word-type pairs (w, w') where w contains `d` at unit position i, w' is w with that unit replaced by X, and both types occur. Ratio to null: R_X = O_X / mean_null(O_X).

**Primary T3**: Delta = log(R_f + R_p weighted: (O_f + O_p) / (E_f + E_p)) - log((O_k + O_t) / (E_k + E_t)), E = null means.

**Null (within-page shuffle)**: within each stratum page x paragraph-first-line flag, the gallows letters occupying the G slots are permuted (each page keeps its counts of k, t, p, f and every word keeps its skeleton; `d` is untouched). B = 1,000 permutations (seed 6104). Per X: observed, null mean, sd, z, ratio. One-sided p for Delta = (1 + #{Delta_null >= Delta_obs}) / (B + 1), Delta_null computed from each permutation the same way.

**Secondary**: token-weighted O (tokens of both members); strata also by unit position class in the word (initial, medial, final); per-letter z for f, p, k, t; position and neighbour profiles (word position class, line-initial word, paragraph-first line, previous and next unit), Jensen-Shannon divergence of each of f, p, k, t from d (descriptive).

### Controls

- **Positive (planted)**: in a copy of the corpus, 30% of word types containing `d` are chosen (seed 6105) and in 30% of their tokens the first `d` becomes `p`. Delta must reach p < 0.01. If not, T3 is uninformative.
- **Text controls** (the round-10 set, from `data10`): Latin Bede, Italian Dante, substitution-encrypted Bede (`substitution_encrypt` seed 1), Timm-style fake (round-23 generator `timm_tokens` on the Voynich running skeleton, seed 8), and token-shuffled Voynich (within page, seed 20261117). For the natural texts the analogue of `d` is the unit with the same frequency rank as `d` in Voynich, and the analogues of k, t, p, f are the units at the ranks of k, t, p, f (stated in the results). Expected: no Delta signal. Reported, not required to pass, but a strong signal in a control is stated next to the Voynich number.

### Verdict rule, test 3

Related in substitution frames if Delta p < 0.05 (single primary test) and the planted control passes; otherwise not shown.

## Overall verdict

Stated from tests 1 and 3 by their rules; test 2 adds stroke order only if validated. A shape-level match and a text-level relation together would be read as "consistent with a composite d + staff + bar"; either alone is reported as such. Nothing here assigns a meaning.

## Outputs

`scripts61/610_crops.py` (re-cut crops, removal, remainders), `611_shape_test.py`, `612_crossings.py`, `613_variants.py`, `614_figure.py`. Results in `results61/`: `crops_meta.json`, `shape_test.json`, `controls_shape.json`, `crossings.json`, `variants.json`, figure `results61/decomposition.png` (original | staff and bar removed | nearest master, rows for f, p, flat-bar, hook, k, t, synthetic composites, f66r column). Report `scripts61/REPORT61_GALLOWS_EIGHT.md`, verdict first.

## Limits stated in advance

- Darkness-map resolution: x-height about 26-35 px in page pixels, stroke width about 3-4 px; the 8-like loop of an f/p is a few strokes wide, and the stem removal erases the part of the loop that crosses the stem. The positive control measures how much that costs.
- Crops come from an automatic alignment; some are cut, merged with neighbours or not gallows. They are not filtered by eye; the stem rule and the remainder size rule are the only filters.
- Masters are single traced shapes (v2); `d` is one master, not a distribution.
- The metric normalises size and stroke weight away; a small closed loop remainder will be near every small loopy glyph (d, o, a, y). The k/t and null-letter comparisons and the specificity table are there for this.
- Eye labels for flat/hook exist for few crops (round 28: about 13 bar, 8 hook for f/p readable); v101 covers f only for flat/hook.
- A shape or text relation does not show that the scribe composed the sign this way, or what it meant.
