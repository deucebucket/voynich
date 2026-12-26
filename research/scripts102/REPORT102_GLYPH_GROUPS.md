> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 102: glyph grouping and alternative inventories (issues #181, #169)

Preregistered: `scripts102/PREREG102_GLYPH_GROUPS.md` (PR #393, merged before any Voynich number). The exploratory, dated addenda are: A2 behaviour grouping (`PREREG102_ADDENDUM_A2.md`, committed before measuring), the section-6 clarification and the split-gallows census. Everything here is structural. No glyph is given a sound or a meaning, and every group is a "shape/structure group, not a reading".

## Verdict

**Preregistered verdict: not interpretable as a whole.** Every instrument's positive-control gate failed, except for the false-slip rate of the slip-call calibration.

| Gate | Result | Why |
|---|---|---|
| A (shape grouping, planted merges and splits on the real crops) | **failed** | Planted splits were correctly rejected (5/5). Planted merges were recovered only for o+y, and only close to the threshold (ARI 0.40 / 0.49; 0.5 needed); r+s, a+e, d+l and k+t were not recovered |
| A2 (behaviour grouping, exploratory addendum) | **failed** | Planted splits 5/5 in Voynich and in Latin; planted merges 2/5 in Voynich (o+y, a+e), 0/5 in Latin |
| B (inventory code length; planted allographs + capitals + merges + noise) | **failed in 2 of 4 texts** | Passes on encrypted Bede and Italian prose. On Bede and Caesar, the single merge s = final-s = capital-s costs +0.022 / +0.007 bits/word (smoothing overhead of the variant model), and the rule requires every true single merge to have Delta <= 0. The TRUE set is best in every text (z -9.5, -6.7, -6.1, -4.4), and wrong merges always cost (+0.08 to +0.69) |
| I2 (information carried by a distinction) | **failed** | Distinct letters merged and given back with 20% label noise come out "undecided", not letter-like, in all 4 texts; the capital modifier is "undecided" in Latin; Voynich I2 / v101 not completed (see part B2) |
| PC-6 (p/t modifier test) | **failed** | The capital modifier's largest feature is the paragraph-initial word (its true planted function), not the paragraph-first line as the gate predicted; same-word frame test z -1.48 (<= -3 needed). The bar modifier passes, and the correct base letter wins in 100% of bootstraps |
| C (slip calls) | **failed (narrowly)** | False-slip rate on real rare Latin letters 0.005 at tau = 0 bits (passes); injected-slip recall 0.73 on Italian (passes), **0.483 on Voynich** (0.5 needed) |

So, by the preregistered rules, nothing below certifies a grouping, merge, split or slip. What follows are secondary readings, labelled as such.

**Secondary readings (not certified):**

1. **Gallows interchangeability is the strongest structure signal.** Every gallows merge codes the held-out text better than EVA does, and better than frequency-matched random merges.
   - The project owner's t = p + k = f together (M10) is the best set: Delta -0.065 bits/word, z -6.7, Holm 2e-10, with the same sign in hands 1, 2 and 3.
   - The alternative pairing k = p (M12; Delta -0.048, z -5.8) beats t = p (M8; -0.042, z -5.4).
   - k = f (M9; -0.022, z -3.8) beats t = f (M11; -0.019, z -3.0).
   - The ch-family merges come next.
   
   Caveats:
   - In the real-language controls, 0 of 30 random merges had Delta <= 0.
   - Shuffled Voynich (same words, different order) also gives Delta < 0 for ch = sh and ckh = cth, because I1 ignores word order.
   - The gate failure is conservative: it penalises true merges.
2. **p = t or p = k: the instruments disagree.**
   - Same-word frames: de-modified p-words match t-word frames better than k-word frames (JS 0.272 vs 0.349; CI of the difference [-0.087, -0.060]; t wins in 100% of bootstraps).
   - Ink shape with the left leg masked: p is no nearer t than k (z +0.08).
   - Round 100's v2-master edit distances (agent aad7db3f07204c998, not gated): p is nearer k (0.585) than t (0.871).
   - Inventory code length: k = p is slightly better than t = p.
   - Behaviour in the text (A2, exploratory): p's nearest unit is f (JS 0.018), and k's nearest is t (0.015).
   
   By behaviour, the data group the gallows as {p, f} and {t, k}; they do not single out t as p's base.
3. **The bent-leg form carries "paragraph first line": it behaves as a modifier, not a free variant.**
   - Given the base letter, bent vs straight shares 0.185 bits with paragraph-first-line (t-p; z +771 against a shuffled-modifier null).
   - It also predicts the next unit (0.142 bits) and the paragraph-initial word (0.061).
   - Hand and section carry almost nothing (0.004, 0.005).
   - The bench forms cph/cfh show the same paragraph-first-line signal (0.148, 0.085).
   
   This fits the project owner's clarification ([project hypothesis, see Research Questions in the ledger]) as a structural description, not a reading.
4. **Shape clusters recover letters only coarsely.**
   - Agreement with EVA: ARI 0.26 (k-means, k = 25) and 0.24 (Ward), NMI 0.39.
   - r and s share one shape cluster (r 309, s 132), and t, k, p and f share one gallows cluster.
   - p, a, ch, e, s and y pass the split rule (not certified, since gate A failed). p's split is the clearest: silhouette 0.44 vs a null of 0.24, stability 0.87.
5. **Split bench gallows (exploratory census, the project owner's case).**
   - Of the 10 loci with both halves boxed, 4 have an s or r (the 2-shape) between the legs in ZL.
   - That is not more often than in ordinary paragraph-first-line text: same-length spans after the first unit give 2.1 ± 1.2 (p 0.12).
   - By eye, in the legible crops the left leg stands on a c-curve followed by o ("c-o"), and the right leg stands between c-curves ("c-c").
6. **Slip candidates.**
   - Of the 200 rare-glyph instances: 59 are called "likely slip" (mostly of y and d), 88 "genuine rare sign" (including all of @132/@133/@196, the halves of the split gallows) and 53 undecided.
   - 329 image crops are flagged "likely mis-transcription or slip".
   - The 388 candidates are in `data102/corrections_candidates.json`, flagged as failing gate C. The corpus is not edited.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Data and controls

- **Text:** corpus 10b running text, 35,070 tokens. Base B0 = lib10 10b units; B1 = de-carved (dch tch sch pch fch -> letter + ch). Units with fewer than 20 occurrences are pooled as RARE in parts B, A2 and 6. Five page folds (seed 102).
- **Crops:** font-v3 (round 95) hand-balanced own-ink crops, 22 classes, about 10,900 instances, not re-extracted (`results95/work/crops`, on the font-v3 branch, git-ignored). Crops for the rare glyphs come from round 35.
- **Controls for part B** (30 frequency-matched random single-pair merges each):
  - Bede, Caesar, Dante, Decameron and encrypted Bede: **0/30 merges with Delta <= 0** (mean Delta +0.12 to +0.30 bits/word).
  - Shuffled Voynich: 4/30 (13%; ch = sh -0.015, ckh = cth -0.009). I1 sees only the word strings, so this mirrors Voynich.
  - Timm generated text: 29/30 (97%). Its letters are drawn uniformly from 15 and are exchangeable, as expected.

## Part A: shape grouping (gate A failed)

- **Features:** 32 x 32 blurred embedding (PCA 40) + HOG (PCA 20) + a stroke-graph block (end points, junctions, holes, skeleton length, ascent, descent, width, aspect, ink), with the blocks weighted equally. k = 25, chosen by silhouette; silhouettes are low everywhere (0.054-0.078).
- **Agreement with EVA:** ARI k-means 0.26, Ward 0.24; NMI 0.39 / 0.39; k-means vs Ward 0.49.
- **Gate A:** planted merges, k-means / Ward ARI: o+y 0.40 / 0.49, r+s 0.04 / 0.01, a+e 0.00 / 0.22, d+l 0.02 / 0.00, k+t 0.00 / 0.00. Planted random splits were correctly not separable (kNN accuracy 0.48-0.58, ARI 0.00). **Failed**: within a pair of letters, the features' main axes of variation are not letter identity.
- **Splits by the preregistered rule (not certified):** a, ch, e, p, s, y. i, k and t have high silhouettes (0.79-0.93) but stability of only 0.01-0.14: a few odd crops split off, not two forms.
- **Least separable pairs:** g|m (kNN 0.51), ckh|cph (0.53), cph|cth (0.54), then g|y and f|p. These would have formed M15 (A-merge), which the gate rule dropped.
- **Outliers and mismatches:** 86 outlier crops. In 4,441 crops (about 40%), the majority letter of the nearest cluster differs from the label: e->o 311, k->t 234, s->r 132, n->d 115, p->t 107. Alignment noise (review 1: about one crop in five mislabelled) and coarse clusters make most of these uninformative.
- **Figure:** `results102/clusters.png` (25 clusters; for each, the 12 crops nearest the centroid and the 3 farthest).

## Part A2 (exploratory addendum): grouping by behaviour (gate A2 failed)

- **Profiles:** left and right neighbour, position in word, word length, line-initial/final, paragraph-first-line and paragraph-initial rates, hand, section. JS distance; average linkage and MDS + k-means; k = 4 by silhouette. The two methods agree at ARI 0.74.
- **Gate:** planted allograph halves are always each other's nearest neighbour (JS 0.0003-0.001). Token-level behaviour splits recover only the planted merges o+y (0.67 / 0.66) and a+e (0.82 / 0.82); r+s 0.20, d+l 0.32 / 0.14, k+t 0.02; Latin 0/5. **Failed**: immediate context does not reliably separate distinct letters, so no M16 behaviour-merge set went to part B.
- **Groups (average linkage):** {gallows, benches, ch, sh, c, d, e, f, h, k, o, p, t, '}, {final class g l m n r s x y}, {a, i}, {q, qo}. HMMs with 2-6 states give the same three blocks (bench/gallows, finals, a/o/i). Sukhotin's vowel class: a, c, e, n, o, qo, y.
- **Named JS distances:**
  - Gallows: p->t 0.070, p->k 0.103 (p's nearest: f, 0.018); f->t 0.062, f->k 0.086 (f's nearest: p); k's nearest is t (0.015).
  - Benches: cph's nearest is cfh (0.020); cth->cph 0.028; ch's nearest is sh (0.017).
  - o / a / y: o's nearest is c (0.121); a->o 0.130; y->o 0.216.
  - r / s: r->s 0.110 (r's nearest: l, 0.038).
  - e / ee / c: e->ee 0.031 (ee's nearest is e); e->c 0.299.
  
  A planted allograph pair sits at about 0.001, so no real pair behaves like a free variant.
- The tall 2-shape (G4, @243/@206) has fewer than 20 occurrences in 10b and cannot be analysed here.

## Part B: alternative inventories (gate B failed in 2 of 4 PC texts; secondary)

The score is held-out bits per word token of the same text, under a lossless two-part code (a merge pays to restore which variant was written). References: C0 (EVA 10b) for carvings, B1 (C1) for merges, C5 for M5. Nulls: 30 frequency-matched random merges or random carvings (100 rare/common pairs for M8-M12). Holm is over the 20 sets that were run; M15 and M16 were not run (gates A and A2).

| set | change | bits/word | Delta | null mean (sd) | z | Holm | hands 1/2/3 Delta | preregistered verdict rule (gate failed) |
|---|---|---|---|---|---|---|---|---|
| M10 | t = p and k = f (the project owner) | 11.5559 | -0.0647 | 11.6385 (0.0123) | -6.7 | 2.2e-10 | -0.120 / -0.051 / -0.050 | supported |
| M14 | ch = sh, cth = ckh = cph = cfh | 11.5602 | -0.0604 | 11.6323 (0.0173) | -4.2 | 2.5e-4 | -0.137 / -0.069 / -0.054 | supported |
| M12 | k = p, ckh = cph | 11.5722 | -0.0484 | 11.6309 (0.0101) | -5.8 | 5.8e-8 | -0.089 / -0.028 / -0.041 | supported |
| M6 | k = t, cth = ckh | 11.5748 | -0.0457 | 11.6346 (0.0149) | -4.0 | 4.5e-4 | -0.082 / -0.024 / -0.041 | supported |
| M8 | t = p, cth = cph (the project owner) | 11.5791 | -0.0415 | 11.6291 (0.0092) | -5.4 | 5.4e-7 | -0.082 / -0.023 / -0.034 | supported |
| M3 | ch = sh | 11.5815 | -0.0391 | 11.6330 (0.0126) | -4.1 | 3.3e-4 | -0.077 / -0.051 / -0.042 | supported |
| M9 | k = f, ckh = cfh (the project owner) | 11.5981 | -0.0224 | 11.6300 (0.0083) | -3.8 | 8.5e-4 | -0.037 / -0.027 / -0.016 | supported |
| M13 | a = o, r = s, e = c | 11.5985 | -0.0220 | 11.6518 (0.0263) | -2.0 | 0.22 | -0.028 / -0.032 / -0.044 | not supported |
| M1 | a = o | 11.5995 | -0.0211 | 11.6448 (0.0158) | -2.9 | 0.024 | -0.017 / -0.026 / -0.033 | supported |
| C2 | round-8 S1 | 11.6176 | -0.0199 | 11.6148 (0.0045) | +0.6 | 1 | -0.022 / -0.015 / -0.020 | not supported |
| M11 | t = f, cth = cfh | 11.6018 | -0.0188 | 11.6306 (0.0094) | -3.0 | 0.015 | -0.031 / -0.026 / -0.011 | supported |
| C1 | de-carved (review 3) | 11.6206 | -0.0169 | 11.6183 (0.0045) | +0.5 | 1 | -0.023 / -0.012 / -0.016 | not supported |
| C3 | round-8 S2 (+iin, aiin) | 11.6239 | -0.0136 | 11.6277 (0.0089) | -0.4 | 1 | -0.018 / -0.007 / -0.007 | not supported |
| M7 | p = f, cph = cfh | 11.6081 | -0.0124 | 11.6208 (0.0061) | -2.1 | 0.20 | -0.017 / -0.012 / -0.007 | not supported |
| M2 | r = s | 11.6114 | -0.0092 | 11.6205 (0.0174) | -0.5 | 1 | -0.022 / -0.012 / -0.023 | not supported |
| C5 | i-runs counted | 11.6290 | -0.0085 | 11.6310 (0.0063) | -0.3 | 1 | -0.019 / -0.002 / -0.000 | not supported |
| M5 | i-strokes collapsed | 11.6227 | -0.0063 | 11.6404 (0.0133) | -1.3 | 0.83 | +0.004 / -0.000 / -0.023 | not supported |
| C4 | round-8 S3 (+qo, eey) | 11.6333 | -0.0042 | 11.6359 (0.0068) | -0.4 | 1 | -0.011 / +0.000 / +0.003 | not supported |
| C6 | e-runs counted | 11.6388 | +0.0013 | 11.6309 (0.0056) | +1.4 | 1 | -0.006 / +0.001 / +0.014 | not supported |
| M4 | e = c | 11.6261 | +0.0056 | 11.6292 (0.0071) | -0.4 | 1 | +0.013 / +0.004 / +0.006 | not supported |

Reading (secondary):

- **Carvings:** every re-carving codes the words slightly better than EVA's 10b carving (C1 -0.017, C2 -0.020 bits/word), but none beats random carvings of the same size, so no carving is special.
- **Merges:** the gallows and ch-family merges stand out; a = o is marginal; r = s, e = c and the i-strokes are not supported.
- **Secondary metrics** move as expected under merges and add nothing. For M10: H2 2.254 vs a null of 2.284 (z -3.2); word types 6,751 vs 7,106 (z -6.4). Positional sharpness, line-start/end and Currier separation stay within ±1.5 sd, except Currier separation under ch = sh (z +2.2).

Full table with the secondary metrics: `results102/inventories.json`, `results102/inventory_table.md`.

## Part B2: information in distinctions (I2) and v101 (gate failed; secondary)

Results: `results102/distinctions.json`. Positive control (Bede, Caesar, encrypted Bede, Italian prose):

- The free allograph a1|a2 is correctly allograph-like in Bede and Caesar (IG_frame -0.04).
- Distinct letters merged and given back with 20% label noise (u|n, c|t) come out "undecided" (IG_frame -0.01 to 0.09, below the 5th percentile of random distinct pairs).
- The capital modifier is "undecided" in Latin (IG 0.0003). It is "conditioned (paragraph first line, ...)" only in the cipher text.

The gate fails, so the Voynich classes below are secondary.

The Voynich I2 stage was stopped before it finished, to close the round. It covers the 12 merge pairs, the v101 gallows distinctions (k -> h/k/W, t -> k/h, p -> g/j, f -> f/u, cth/ckh -> K/H) and the shape-split halves. Its gate had already failed, so it could only have given secondary classes. It reruns with `python3 scripts102/1025_distinctions.py voynich` (about 1 hour on 1 core), and `results102/distinctions.json` holds the PC part only. The v101 question therefore stays open for a later round. Section 6b gives the same kind of feature reading for the bent/straight gallows distinction.

## Section 6: p = t (bent leg) and f = k (PC-6 failed; secondary)

| Instrument | t-p | k-p | k-f | t-f |
|---|---|---|---|---|
| 6a displacement cosine (p-t vs f-k; p-k vs f-t); null of random letter quadruples | 0.66 (z +1.85, p 0.032, Holm 0.10) | 0.28 (z +0.77, p 0.22) | (same as t-p) | (same as k-p) |
| 6a masked distance (left leg removed) | p nearer t than k? no (z +0.08, p 0.53) | | f nearer k than t? yes (z -2.59, p 0.005, Holm 0.038) | |
| 6b MI(bent; paragraph-first-line \| base), bits | 0.185 (z +771) | 0.164 (z +1005) | 0.049 (z +492) | 0.061 (z +267) |
| 6c frame JS (lower = same word frames), z vs random rare/common pairs | 0.272 (z -2.4, Holm 0.058) | 0.349 (z -2.0, Holm 0.10) | 0.338 (z -2.0, Holm 0.10) | 0.290 (z -2.3, Holm 0.065) |
| 6c share of de-modified word types attested | 0.336 | 0.326 | 0.454 | 0.431 |
| 6d inventory Delta bits/word (z, Holm within section 6) | -0.042 (z -5.4, 3.3e-7) | -0.048 (z -5.8, 3.7e-8) | -0.022 (z -3.8, 6.1e-4) | -0.019 (z -3.0, 0.010) |

Pairing comparisons:

- **p:** frames favour t over k (difference -0.077, 95% CI [-0.087, -0.060], 100% of 1,000 page bootstraps). The inventory favours k slightly (-0.048 vs -0.042). Shape does not decide: masked, there is no difference; round 100's unmasked v2 masters put p nearer k (0.585 vs 0.871).
- **f:** shape favours k (z -2.6) and so does the inventory, slightly (-0.022 vs -0.019). Frames favour t (difference +0.048, CI [+0.029, +0.059]).
- **Benches:** cph frames match cth better than ckh (-0.075), and cfh frames also match cth better than ckh (+0.071 for ckh-cfh vs cth-cfh).

**Which pairing wins:** none consistently. Frames say p-t and f-t. Shape and code length lean towards p-k and f-k. Behaviour groups p with f and k with t. The one consistent fact is what the bent-leg form carries: the paragraph's first line, then the next unit, and not hand or section. Figure: `results102/pt_modifier.png`.

PC-6 details:

- The capital modifier's MI with the paragraph-initial word is 0.020 (z +880), larger than with the paragraph-first-line (0.009, z +367). The capital was planted on paragraph-initial words, so this is its true function; but the preregistered rule named paragraph-first-line, so the gate fails.
- The bar modifier's largest feature is position in word (0.042, z +1225): passes.
- Capitals' frames against random pairs: z -1.48 (<= -3 needed): fails.
- The correct base wins in 100% of 200 bootstraps.

## Addendum: split stretched bench gallows (exploratory, dated 2026-11-22)

These are round 35's G1a (@132/@216, the left half) and G1b (@133/@196, the right half). 10 loci have both halves boxed (f8r.14, f8v.1, f30v.1, f35r.1, f80r.34, f86v6.13, f95v1.1, f99v.37, f100v.14, f102r2.16), and 7 have one half only. Contact sheet: `results102/split_gallows.png`; crops: `results102/split_gallows/`.

| locus | ZL between the halves | by eye: under left leg / interior / under right leg |
|---|---|---|
| f8r.14 | o | c-o / o / c-c |
| f8v.1 | od.soo | c-o / o 8, 2-shape, o o / c |
| f30v.1 | s | c / tall 2-shape / c-c |
| f35r.1 | oo.r,choly | c-o / o o, 2-shape, c c o 8 / c-c |
| f99v.37 | eol,so | c-o / 8, 2-shape, o / c-c |
| f102r2.16 | ol.d | c-o / l, tall 8 / c-c |
| f100v.14 | dee | c / tall 8 (d) / c-c |
| f95v1.1 | olteedy | leg at l / o, run of gallows / c-o |
| f86v6.13 | ol | crop unclear (bar with loops; box confidence low) |
| f80r.34 | (nothing) | crop does not show the construction (box confidence medium); not read |

1. **Interior shapes:** the 2-shape (ZL s or r) sits between the legs at 4 loci (f8v.1, f30v.1, f35r.1, f99v.37), and a tall 8/d form at 2 (f100v.14, f102r2.16). Automatic component matching found r-like components 3.4x and 5.6x the height of the local x-height glyphs at f100v.14 and f35r.1. These ratios are at the 89th and 99th percentiles of ordinary s/r height ratios (n > 4,000).
2. **Rate:** 4 of 10 interiors contain an s or r, against 2.10 ± 1.17 for spans of the same length after the first unit of paragraph-first lines (10,000 draws; p = 0.12). The 2-shape is not more frequent between the legs than in ordinary paragraph-opening text.
3. **Under the legs** (by eye, legible crops): the left leg stands on a c-curve followed by o ("c-o") in 6 of 8, and the right leg stands between c-curves ("c-c") in 6 of 8. This is the ordinary bench-gallows construction (c + leg + h), with the bench letters pulled apart. The project owner's observation ([project hypothesis, see Research Questions in the ledger]) matches: the right leg is c-c and the left leg is c-o.

RF1b writes G4 (@206/@243, the "2 on a flat foot") for some ZL r. The RF1b and v101 lines for these loci are in `results102/split_gallows.json`.

## Part C: "mistakes" (gate C failed narrowly)

- **Calibration on real rare Latin letters** (Bede y z k v, Caesar y; 202 instances): false-slip rate 0.005 at tau = 0 bits. Real rare letters almost never sit where a common letter would give an attested word.
- **Injected slips** (300 per text, injected in rounds of 15 so the injected sign stays rare):
  - Italian prose: recall 0.73 (237 called slip).
  - Voynich: recall **0.483** (190 called slip, 71 undecided, 39 genuine).
  
  Gate C needs >= 0.5 on both, so it fails.
- **Base rate:** for 72.7% of common-glyph instances in real Voynich words, some other common glyph also gives an attested word (one-edit neighbour density). "Slip of X" is therefore easy to reach by chance, and the true letter is often not the most probable one, which is why the Voynich recall is low.
- **Calls on the 200 rare-unit instances** (10b units with < 20 occurrences, voynich_all): **59 likely slip, 88 genuine rare sign, 53 undecided.**
  - Likely slips, by glyph: b 12, u 5, @152 3, z 3, @206 3, @175 3, j 3. Proposed common glyph: y 23, d 13, n 6, k 5, ch 4.
  - Genuine, by glyph: all of @133 (11), @132 (10) and @196 (5), which are the split-gallows halves. That fits round 35's "decorated ordinary bench gallows, not a new letter": they are not single-glyph slips. Also j 5, @162 4, @191 4, v 4.
  - Examples (LR in bits; attested count of the proposed word on other pages):
    - f31r.1 qokee@149; -> qokeey (29.5, 301)
    - f105r.1 @199;aiin -> daiin (26.7, 810)
    - f84r.27 @146;chedy -> lchedy (26.2, 116)
    - f78v.10 qoke@166;dy -> qokeedy (25.7, 304)
    - f45r.9 @201;or -> chor (25.6, 208)
    - f113v.15 @187;ar -> dar (24.3, 284)
- **Image crops:** 1,802 label mismatches and outliers with word context.
  - 329 + 2 are called "likely mis-transcription or slip" (top: m->l 26, k->t 23, s->d 23, s->r 15, p->t 14).
  - 1,406 are called "label consistent with context".
  
  These rest on a noisy alignment and coarse clusters (gate A failed). Treat them as a list for eye checking, not as findings.
- **Output:** `data102/corrections_candidates.json`: 388 candidates (59 rare-glyph + 329 image). Each gives folio, line, word, position, glyph, proposed glyph, LR, margin, attested count and, where one exists, a crop path; the file carries `gate_C_pass: false`. Slips sheet: `results102/slips.png`. The corpus is not edited.

## Dashboard

105 groups were pushed to the workshop Groups tab (`PUT /api/manuscripts/voynich/glyph-groups/<set>:<group>`):

- r102-kmeans: 25 shape clusters
- r102-eva-split: within-letter halves
- r102-outliers
- r102-split-gallows: 10 loci, span + interior crops
- r102-behaviour: the A2 groups

Each set carries its gate verdict. The project owner's flags (`GET /api/events?kind=group_flag`): none at report time. JSON copies are in `results102/glyph_groups/`.

## Deviations

1. In PC-B, the wrong sets were run as single wrong pairs (a1 = o, e = i, d = l), not as sets "of the same size" as TRUE. e = i is absent in the encrypted text, which has no symbols of those names.
2. Part C calibration letters: x is not rare in Latin (hundreds of occurrences), so the rare letters used are those with fewer than 200 occurrences: Bede y z k v, Caesar y.
3. The first Voynich part-B run crashed in the rare/common null: when a bench unit was drawn as the rare member, it was deleted from the matched pool, which then lacked that key. It was fixed (excluded instead of deleted) and rerun from scratch. No Voynich part-B number had been read.
4. The HMM classes use the first 4,000 words (Baum-Welch cost). A2's k (4) is at the bottom of the addendum's range.
5. For the encrypted text, I2's references widen the frequency match (factor 8) when no partner exists within factor 2.
6. A2 and the split-gallows census are exploratory, dated addenda (2026-11-22), not part of the PR #393 preregistration.

## Limits

- I1 uses one model family (word frequency + unit 4-gram). The variant model's add-0.5 smoothing makes even true allograph merges cost a little, which is why gate B failed. That bias is against merges, so the Voynich gallows merges beat EVA despite it.
- The shape features come from 90 pages through a noisy alignment. Silhouettes are low everywhere (< 0.08), so letter identity is only a weak axis of the crop features.
- Behaviour grouping sees only immediate context. As its own gate shows, distinct letters that share contexts (k/t, r/s) cannot be separated by it.
- The split-gallows census has 10 loci, and its by-eye column is one reader's reading of the crops.
- Everything is structural. A merge that codes the text well says the units are interchangeable for prediction, not that they are one letter to the writer, and no reading follows from it.

## Files

- **Scripts:** `scripts102/lib102.py`, `1021_inventories.py` (part B), `1022_partA_clusters.py`, `1023_pt_modifier.py`, `1024_slips.py`, `1025_distinctions.py`, `1026_split_gallows.py`, `1027_summary.py`, `1028_dashboard.py`, `1029_behaviour.py` (A2), `1030_pt_figure.py`.
- **Results:** `results102/inventories.json`, `inventory_table.md`, `partA_summary.json`, `behaviour.json`, `pt_modifier.json`, `distinctions.json`, `slips.json`, `split_gallows.json`.
- **Figures:** `clusters.png`, `slips.png`, `pt_modifier.png`, `split_gallows.png`.
- **Dashboard JSON:** `glyph_groups/`.
- **Job log:** `results102/work/jobs_B.jsonl`, the checkpoint of every part-B evaluation. The large intermediates (`results102/work/partA_*`) are git-ignored.
