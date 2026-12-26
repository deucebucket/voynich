> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 61: is the one-legged gallows an "8" (EVA d) on a staff with a bar? (issues #181, #169)

Preregistration: `scripts61/PREREG61_GALLOWS_EIGHT.md` (PR #261, merged before any distance, crossing call or variant count was computed). Four exploratory add-ons were requested after the merge. They are marked **exploratory** below and are not part of the verdict.

## Verdict

**Not shown.** The composite-sign reading (f/p = d + staff + bar) is not supported by the tests that could be interpreted, and the shape test could not be interpreted.

1. **Shape: not interpretable by the preregistered rule.** The synthetic positive control failed. Real d crops glued to a stem and bar came back as d in only 16.6% of cases (required 40%), with median S_d 0.37 (required 0.10 or less). The o-composites were not recovered as o either. The raw numbers, which cannot be read as evidence: f/p remainders sit closer to d than k/t remainders do (mean S_d 0.50 vs 0.68, z -11.0) and closer than null-script letters do (0.74, z -14.6), Holm p 0.0002 for both. But d is not their nearest master (the most frequent is @152, at 10%). The same remainders are also closer to s (0.30), and they also move towards o and a. The removal rule leaves a loop with a tail, and that is "s-like" as much as "d-like".
2. **Crossing order: no order established.** The overlap-darkness method passed its preregistered synthetic validation at page resolution (accuracy 0.89, call rate 0.46). It makes confident calls at chance accuracy (0.53) when the ink is transmissive, though, and the real-Latin check on f116v could not be done. On 636 Voynich stem crossings in 252 f/p crops it decided only 19%: staff on top in 67 calls, crossing stroke on top in 53 (share 0.56, 95% CI 0.47-0.64). Neither order (8 first, or staff first) is shown.
3. **Text: f/p are not d-variants.** Words with d replaced by f or p occur less often than the within-page gallows shuffle predicts, and no more often than d->k/t words. Delta -0.072 (z -1.97, p 0.975); with unit-position strata, -0.135 (p 1.0). The planted d->p control is detected (p 0.001).

No meaning is assigned to any glyph.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

Add-ons, relayed by the coordinator: [project hypothesis, see Research Questions in the ledger] / [project hypothesis, see Research Questions in the ledger].

Context: the f66r margin column (`data56` f66r_m08, m15, m16; ZL `f` at column lines 23, 30, 31), round 28 (`scripts28/REPORT28_GALLOWS_VARIANTS.md`), and the v2 masters `f_flatbar`, `f_hook`, `p_flatbar`, `p_hook`.

## 1. Shape decomposition

Crops: round-28 records were re-cut whole with round 30's `crop_gallows` and `clean_patch`. The preregistered rule finds the stem (columns covered in the lowest 40%, a fitted line, traced to at least 0.6 H), erases a band of w + 1.5 px around the staff and everything left of the leftmost stem, and drops small specks. Masters: 74 traced v2 glyphs, with gallows-containing glyphs excluded. Metric: the round-45 combined distance with round-45 calibration constants, minimum over 8 orientations. S_d is the fraction of other masters nearer than d (0 = d nearest, about 0.5 = a typical master).

| Group | Usable / total | No stem | Empty remainder |
|---|---|---|---|
| f | 70 / 100 | 19 | 5 |
| p | 231 / 300 | 39 | 11 |
| k (sample) | 472 / 600 | 95 | 16 |
| t (sample) | 461 / 600 | 103 | 20 |
| null-script letters | 596 / 1,140 | 351 | 193 |
| synthetic d + staff + bar | 193 / 200 | 2 | 5 |
| synthetic o + staff + bar | 189 / 200 | 0 | 11 |

### Controls (required before reading Voynich numbers)

| Control | Required | Result | Pass |
|---|---|---|---|
| d-composites: d nearest | ≥ 40% | 16.6% (bar 19.6%, hook 13.5%); most frequent nearest @154 (23%) | no |
| d-composites: median S_d | ≤ 0.10 | 0.37 | no |
| d-composites vs k/t (P1 statistic) | p < 0.001 | 0.348 vs 0.677, z -15.9, p 1e-4 | yes |
| o-composites: median S_o < median S_d | yes | 0.63 vs 0.58; o nearest in 8.5% | no |

**Test 1 is not interpretable.** Erasing the staff band and everything left of it also removes the part of the glued loop that crosses the stem, and what is left is no longer recognisable as its source at this metric's resolution. The control was built to that preregistered geometry, with the loop centre 0.10-0.60 loop widths right of the stem. The control can still separate composites from k/t, but it cannot identify the glued glyph.

### Primary tests (reported, not interpretable)

| Test | f/p mean S_d | Comparison | z | p | Holm |
|---|---|---|---|---|---|
| P1 f/p vs k/t | 0.497 (n 301) | 0.677 (n 933) | -11.0 | 1e-4 | 0.0002 |
| P2 f/p vs null letters | 0.497 | 0.745 (n 596) | -14.6 | 1e-4 | 0.0002 |

Most frequent nearest master for the f/p remainders: @152 10%, @134 7%, @169 6%, l 5%. d is not among the top 10.

Mean S for d, o, a, y, s: is the shift specific to d?

| Group | d | o | a | y | s |
|---|---|---|---|---|---|
| f/p | 0.50 | 0.78 | 0.65 | 0.53 | **0.30** |
| k/t | 0.68 | 0.89 | 0.76 | 0.56 | 0.36 |
| null letters | 0.74 | 0.88 | 0.65 | 0.39 | 0.33 |
| synthetic d | 0.35 | 0.65 | 0.49 | 0.35 | 0.17 |
| flat bar (n 28) | 0.59 | 0.84 | 0.63 | 0.58 | 0.34 |
| hook (n 9) | 0.34 | 0.67 | 0.66 | 0.48 | 0.23 |

The f/p remainders move towards d (-0.18 vs k/t) more than towards o or a (-0.11 each), but they are closer to s than to d in absolute terms. The synthetic d-composites are also closer to s (0.17) than to d (0.35), which shows the removal turns a cut 8 into an s-like hook.

### Secondary tests (own Holm family; all p_Holm ≤ 0.024; not interpretable, same control failure)

| Split | n | Mean S_d | k/t comparison | z |
|---|---|---|---|---|
| f only | 70 | 0.53 | 0.68 | -5.2 |
| p only | 231 | 0.49 | 0.68 | -10.5 |
| flat bar (eye `bar` or v101 `u`) | 28 | 0.59 | 0.68 | -2.1 (p 0.024) |
| hook (eye `hook` or v101 `w`) | 9 | 0.34 | 0.68 | -4.5 |
| p, v101 `g` | 67 | 0.52 | 0.68 | -5.6 |
| p, v101 `j` | 66 | 0.47 | 0.68 | -7.1 |
| hand 1 (vs k/t of hand 1) | 134 | 0.50 | 0.66 | -7.0 |
| hand 2 | 125 | 0.52 | 0.70 | -6.8 |
| hand 3 | 34 | 0.44 | 0.67 | -4.1 |
| staff only (bar kept), vs k/t | 314 | 0.67 | 0.71 | -2.6 |
| staff only, vs null | 314 | 0.67 | 0.77 | -7.3 |

Hand 5 has too few f/p crops. The **flat-bar forms the project owner pointed at are the least d-like** of the f/p groups (0.59). The hook forms are the most d-like (0.34, n 9).

**f66r column** (descriptive): m08 nearest @166, S_d 0.30; m15 nearest @152, S_d 0.19; m16 nearest @134, S_d 0.34. d is not the nearest master for any of them.

Figure: `results61/decomposition.png`. Each row shows examples (seeded, not chosen by eye) of original | staff and bar removed | nearest master. Rows: f, p, flat bar, hook, k, t, synthetic d and o composites, the f66r column, and f57v ring position 9.

## 2. Ductus at crossings

Measured on the darkness maps around f/p: stroke width 5.5 px, stroke darkness 0.39 (sd 0.07 across crops), background sd 0.031.

| Synthetic crossings (n 400 each; geometry known exactly) | Call rate | Accuracy among calls |
|---|---|---|
| partly opaque ink, page resolution | 0.46 | **0.89** |
| partly opaque ink, 4x | 0.58 | 0.91 |
| transmissive ink, page resolution | 0.55 | 0.53 |
| transmissive ink, 4x | 0.65 | 0.50 |

- The preregistered synthetic criterion is met (accuracy ≥ 0.80, call rate ≥ 0.30). Three things weaken it. The synthetic strokes differ in darkness more than real ones do (sd 0.12 assumed vs 0.07 measured). The geometry was known exactly. With transmissive ink the method still calls 55% of crossings, at chance. Which ink model applies to the Voynich ink is not known.
- f116v real check: **not done**. On the three note lines, fewer than 8 `t` crossbars actually cross a stem (the bars sit on top), and the `+` and `x` crossings have no known order.
- Voynich: 636 crossings of the staff with another stroke, in 252 f/p crops. 81% are undecided. Of the calls, 67 put the staff on top and 53 the crossing stroke, a staff-on-top share of 0.56 (Wilson 95% CI 0.47-0.64). By group: f 10/16, p 57/104, flat bar 6/7, hook 3/4, hand 1 45/73, hand 2 16/36. **No stroke order is established.** The calls are split close to evenly, and the method cannot tell partly opaque ink from transmissive ink. This agrees with round 55 ("the resolution does not allow reliable stroke order at crossings").
- Continuity (descriptive): all 252 crops with a called or uncalled crossing have ink on both sides of the staff in the upper part (that is how crossings were found). That is the visual "loop across the stem", but it does not say which stroke came first.

## 3. Distribution: does the text treat f/p as related to d?

Corpus 10b running text, with pch/fch/tch/dch/sch/qo split. O_X = distinct word-type pairs (w with d, the same w with that d replaced by X). Null: within each page x paragraph-first-line stratum, the gallows letters k t p f are permuted among gallows slots (1,000 permutations).

| | O_f | O_p | O_k | O_t | Delta | z | p |
|---|---|---|---|---|---|---|---|
| Voynich | 88 (null 92.1, z -0.7) | 156 (181.8, z -3.7) | 391 (403.0, z -1.5) | 308 (327.0, z -2.2) | **-0.072** | -1.97 | 0.975 |
| Voynich, strata + unit position | 88 (97.4) | 156 (190.8, z -5.1) | 391 (393.2) | 308 (328.3) | -0.135 | -3.96 | 1.0 |
| Token-weighted | | | | | -0.253 | | 1.0 |
| **Planted d->p (positive)** | 85 | 268 | 375 | 299 | +0.136 | +3.87 | **0.001 (pass)** |

| Control (analogue of d; analogues of f p k t by frequency rank) | Delta | p |
|---|---|---|
| Latin Bede (t; x q o l) | +0.451 | 0.001 |
| Encrypted Bede (same letters, substituted) | +0.451 | 0.001 |
| Italian Dante (n; b g s m) | -0.146 | 0.92 |
| Timm fake (d; f p k t; the generator never produces f/p) | -20.7 | 0.14 |
| Token-shuffled Voynich | -0.023 | 0.70 |

- The planted control is detected through Delta. Note that after planting, O_p is still not above its own null (268 vs 275), because the relabel null also carries the planted p's. Delta picks up the planted frames through the k/t side. The per-letter z values are therefore a weak guide.
- The Bede analogue gives a signal on tiny counts (2-9 pairs per letter), and the letter choice by frequency rank is arbitrary. It shows that Delta can be positive in a natural text, and that Voynich's Delta is not.
- Context profiles (descriptive, Jensen-Shannon divergence from d): word-position profiles are similar (f 0.001, p 0.015, k 0.037, t 0.018). f/p differ from d by being in paragraph-first lines (80% and 84% vs d 22%; JS 0.25 and 0.29), the round-28 opener pattern. Their next-unit profiles are as far from d as k/t are (f 0.40, p 0.47 vs k 0.35, t 0.33).

Verdict for test 3: **not shown**. In word frames, f and p substitute for d no more than k and t do. Both fall slightly below the shuffle null.

## Exploratory add-ons (requested after the prereg was merged; not preregistered, no verdict)

### A. f57v ring 3, positions 3 (d), 8 (m), 9 (f), all 4 repeats (`results61/f57v_ring.json`)

Remainders after the round-61 rule, and the whole sign, compared with the masters and with the other signs of the same repeat (8 orientations). "Rank of ring d" is the rank of the same repeat's position-3 d among the other 16-17 ring signs (1 = nearest).

| Repeat | Pos 8 (m) | Pos 9 (f): remainder | Pos 9 (f): whole sign |
|---|---|---|---|
| 1 | no stem found; whole: rank of ring d 8/16 | rank 9/16, nearest master @163 | rank 15/16 |
| 2 | remainder empty; whole: rank 8/17 | no stem found | rank **2**/17 |
| 3 | no stem; whole: rank 17/17 | rank 15/17 | rank 16/17 |
| 4 | no stem; whole: rank 8/17 | rank 4/17, nearest master @172 | rank **2**/17 |

The m sign is not decomposable by the rule (no stem in 3 of 4, and the fourth leaves an empty remainder). As a whole it is never near the ring's d. The f sign is near the ring's d in 2 of 4 repeats as a whole sign and in 0 of 3 as a remainder. Position 3 (d) itself is close to master d only in repeat 3 (S_d 0.01, d second nearest after @164). In the other repeats its trace is nearer to @-code masters (S_d 0.12, 0.07, 0.52).

### B. Handwritten apothecary signs vs f57v positions 3, 8, 9 (`results61/apothecary.json`, `data61/apothecary_hand/`)

Sixteen handwritten signs were gathered:
- libra: 3 from Wellcome MS.683 f. 36r (NE Italy, mid-15th c.) and Cappelli's "libbre XV f.";
- uncia: 3, from Cappelli;
- drachma: 2, from Cappelli;
- scrupulus: 1, from Cappelli;
- six z-forms (ounce/dram, ambiguous without context) from MS.683 and Wellcome MS.542 f. 84r (early 15th c.).

The Cappelli entries are his 1901 drawings of medieval forms. Uncia, drachma and scruple were not found in a manuscript image. The signs were rotated every 5 degrees counter-clockwise. The baseline gets the same freedom: the other 15 ring signs of all repeats, and 500 null-script letters.

Pound sign (libra) only. "Chance" is the share of other ring signs that fit at least as well.

| Repeat | Pos 3 (d): best sign, chance | Pos 8 (m): chance | Pos 9 (f): best sign, angle, chance vs ring / null letters |
|---|---|---|---|
| 1 | Cappelli libbre, 0.13 | 0.40 | 0.78 / 0.93 |
| 2 | Cappelli libbre, 0.03 | 0.15 | MS.683 libra a, 5°, 0.18 / 0.53 |
| 3 | MS.683 libra a, 0.017 | 0.75 | 0.75 / 0.92 |
| 4 | Cappelli libbre, 0.03 | 0.28 | **Cappelli libbre XV f., 140° left, 0.017 / 0.002** |

- The project owner's case, repeat 4 position 9 turned about 140° left, is the closest pound-sign fit among the ring signs (rank 1 of 17). The 140° angle agrees with his [project hypothesis, see Research Questions in the ledger].
- The same sign position in the other three repeats does not fit (chance 0.18-0.78). The repeat-4 case is the one the project owner chose after looking.
- Across 12 queries x 4 target sets, a few low values are expected by chance. The ring's d (position 3) fits the pound sign about as well (chance 0.017-0.13).
- Against any sign type, the best fits are scattered (z-forms, uncia) with no position-consistent pattern.
- Symbol Lab set added: "Apothecary signs (handwritten)" (`apothecary_handwritten`).

### C. Two-loop p as "two 8s with merged lower circles" (`results61/two_eights.json`)

Templates: two d masters side by side, offset 0.35-0.80 of a width. Competitors get the same offset grid: o+o, 572 pairs of 12 common glyphs, and 120 pairs of null-script letters, all in 8 orientations. Statistic: the fraction of competitor templates nearer than the best d+d template.

| Group | n | Median fraction nearer than d+d | d+d beats o+o |
|---|---|---|---|
| **Positive control: synthetic p (two real d's + stem + flourish), full rule** | 80 | 0.60 | 26% |
| synthetic p, staff only | 80 | 0.96 | 3% |
| paragraph-initial p (flourished), full rule | 60 | 0.94 | 12% |
| other p | 171 | 0.92 | 15% |
| t (comparison) | 461 | 0.95 | 11% |

The positive control is weak: even synthetic two-d p's leave a remainder that is nearer to 60% of the other pair templates than to the d+d template. **Uninformative.** The real p's look no more "two 8s" than t's do (flourished p vs t, p 0.22).

### D. Named cases

The f66r column is covered in section 1. The f57v ring is covered in A and B.

## Limits

- Resolution: x-height about 26-35 px and strokes about 5 px in the darkness maps. A small loop that crosses the staff loses its crossing part when the staff is erased, and the positive control shows the shape metric then cannot identify it. A finer decomposition (stroke tracing instead of band erasing) would need a new preregistration.
- The crops are automatic and not filtered by eye. Some include neighbours (for example `cc`, `o` joined to the gallows), and these neighbours remain in the remainder.
- d is one traced master. The metric normalises size and stroke weight.
- The crossing method assumes partly opaque ink; with transmissive ink it fails silently. No real crossing of known order was available.
- The substitution test counts word types. Its null keeps page x line-type gallows counts but not word-internal context. The Bede analogue shows Delta can be positive on small counts.
- Eye labels for flat/hook are few (28 flat, 9 hook). v101 covers flat/hook for f only.
- Add-ons A-C are exploratory, chosen after the prereg, and include post-hoc picks (repeat 4 position 9).
- `results61/remainders.npz` and `data61/apothecary_hand/_raw/` are gitignored and rebuilt by `scripts61/610_crops.py` and `scripts61/615_build_apothecary_signs.py`.

## Reproduce

`python3 scripts61/610_crops.py && python3 scripts61/611_shape_test.py && python3 scripts61/612_crossings.py && python3 scripts61/613_variants.py && python3 scripts61/614_figure.py`. Add-ons: `615_build_apothecary_signs.py` (fetches once into `data61/apothecary_hand/_raw/`), `616_two_eights.py`, `617_apothecary.py`. CPU only, about 25 minutes in total.

Deviation: one bug was fixed in the synthetic-composite builder before any statistic was computed. The stem thickness had been multiplied by the sub-pixel shift factor. The rule, the metric and the tests are unchanged.
