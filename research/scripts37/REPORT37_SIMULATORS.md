# Round 37: simulator families against the Voynich fingerprint (scoreboard gate G3)

Preregistration: `scripts37/PREREG37_SIMULATORS.md` (PR #214, merged before any measurement). Code: `scripts37/`. Outputs: `results37/` (`fingerprints.jsonl`, `splits.jsonl`, `scores.json`, `confusion.json`, `tables.md`, figures `round37_zmap.png`, `round37_confusion.png`). Refs #155, #188, #181, #48.

No decipherment is claimed and no meanings are assigned. "Reproduces" means a simulator's output lands within 2 combined sd of the Voynich value on that number. It does not mean the manuscript was made that way.

## Verdict

1. **No family reproduces most of the profile.** The best single setting reproduces 9 of 23 scored metrics: **F4 table/grille (Rugg-style) with a separate table per section and Currier cell** (`grille_R40_cell`). Next are F2 heavy Latin abbreviation (`abbr_heavy`, 8), F1 verbose encoding (`t9_bede`, 6), F3 self-citation (`sc_k3`, 5) and F5 the round-34 log (`log_nomoon`, 5). Three of those metrics are weak: M14 and M15 are page-level and do not change under a within-page shuffle, and the shuffle control also reproduces M19. Without those three the best setting scores 6 of 20 (the grille per cell again), with F2 heavy at 5 and F3 `sc_k3` at 4. The families are close together. None comes near the profile.
2. **Eight metrics are not reproduced by any setting of any family.** They are the line-edge and twin-density metrics: line-final enriched words (M10), line-initial enriched words (M11), qo/o and ch/sh twin pair share (M12, M13), slot constraint at the first word of the line (M18), line-first and line-last word distinctiveness (M21, M22), and the line-final word-end class, the -m/-g analogue (M23). Two more items fail for every family as well. The round-15b battery distance (M24): every family's best mean is above tau = 1.090 (best F5 1.44, F1 1.67), while the within-page shuffled Voynich sits at 0.28. The label-vs-text word shape cannot be measured, because the running skeleton has no labels.
3. **The line is where every simulator fails.** The families that make words by local rules (F1 to F4) give flat lines: about 0 enriched line-edge words against Voynich's 15 and 17, and line-edge JS divergence about 0.001 against 0.14 and 0.065. The log (F5) has line structure by design, but too much of it: line-first JS 0.57. It also has the wrong twin profile (every qo word has an o twin).
4. **Each family reproduces a different part of the profile.** Self-citation is the only family that reproduces the doubling ratio, one-glyph twin adjacency, Zipf slope and (with the opener rule) paragraph-opener uniqueness. It fails h2 (3.57 vs 2.61). The grille and verbose encoding reproduce h2 and word length. Abbreviation reproduces type/token and hapax. No single process combines these.
5. **G3 passes.** Held-out seeds are classified to the right family 95.5% of the time (63 of 66; criterion ≥ 80%). The setting-level accuracy is 74.2%, and the leave-one-setting-out family accuracy is 85.0%. The five families are distinguishable on this fingerprint, so the fingerprint can tell these kinds of process apart.
6. **Controls and the positive control pass.** Planted targets: the target's own family ranks first in 22 of 22 cases, and the target's own setting reproduces at least 80% of the metrics in 18 of 22 (threshold 18). The language controls behave as in earlier rounds. The shuffle control behaves as expected, except that h2 changes under a word shuffle (see Deviations D2).

## What was run

- **Skeleton:** `voynich_running` 10b, 35,070 tokens. Every simulator keeps all metadata and replaces only the words (EVA units).
- **Families:** 22 settings × 10 seeds (0-9), plus seed 10 of each setting as a positive-control target. Settings exactly as preregistered:
  - F1 verbose/squeezed encoding of Bede or Italian prose: letters, 8-key T9 merge, key-pair squeeze, positional start/middle/end chunks drawn from Voynich chunk pools; plus one setting without positional variants.
  - F2 Pliny (Latin, technical): light abbreviation (prefix and ending signs), heavy abbreviation (plus contraction of the top 40 words and suspension), and the Gaskell and Bowern abbreviated Pliny. Letters are rank-matched to Voynich units, and signs are drawn from the Voynich chunk pools.
  - F3: the round-23 Timm generator unchanged, plus a new line-lookback self-citation generator (k = 1 or 3 lines; fresh share 0.10 or 0.30; an optional paragraph-opener gallows rule). Edits use the round-36 twin list and slot-pool prefix and suffix changes.
  - F4: Rugg-style prefix/core/suffix table with a 3-hole grille: R = 40 with step 1, random placement, or one table per section × Currier cell; and R = 15.
  - F5: the round-34 `sim_log` with the moon cycle, without it, and with the weekday markers.
- **Fingerprint:** 23 scored metrics (M1-M23) plus the 15b distance (M24), all computed with imported functions (`scripts37/common37.py` lists the source of each).
- **Scoring:** z = (V − m) / sqrt(sd_seeds² + sd_V²), where sd_V comes from 20 random page-halves of Voynich (sd(A − B)/2). A metric is reproduced when |z| ≤ 2. D is the RMS of |z| capped at 10. Families are ranked by their best single setting.
- Run time: about 14 minutes on 12 workers (257 full fingerprints with the 15b battery, 920 half-corpus fingerprints).

## Family ranking (best single setting)

| rank | family | best setting | reproduced (of 23) | reproduced excl. M14, M15, M19 (of 20) | D | union over settings | best 15b D (tau 1.090) |
|---|---|---|---|---|---|---|---|
| 1 | F4 table/grille (Rugg-style) | grille_R40_cell | 9 | 6 | 6.86 | 10 | 1.90 |
| 2 | F2 Latin abbreviation shorthand | abbr_heavy | 8 | 5 | 6.78 | 8 | 2.07 |
| 3 | F1 verbose/squeezed encoding | t9_bede | 6 | 3 | 6.79 | 7 | 1.67 |
| 4 | F3 self-citation (Timm-style) | sc_k3 | 5 | 4 | 6.80 | 10 | 1.89 |
| 5 | F5 round-34 log (known negative) | log_nomoon | 5 | 3 | 7.78 | 6 | 1.44 |

All 22 settings, ranked: `results37/tables.md` ("Per setting").

## Per-metric table

Each family cell shows its setting with the smallest |z| on that metric: R = reproduces (|z| ≤ 2), - = fails, followed by the setting's mean and z. The last column counts the settings, out of 22, that reproduce the metric.

| metric | Voynich | sd_V | F1 verbose | F2 abbreviation | F3 self-citation | F4 grille | F5 log | shuffle ctl | settings |
|---|---|---|---|---|---|---|---|---|---|
| M1 h1 unit entropy | 3.989 | 0.008 | - (3.675, z 2.7) | R (4.050, z -1.6) | R (3.996, z -0.4) | R (3.953, z 1.6) | - (3.683, z 7.0) | R | 8 |
| M2 h2 conditional entropy | 2.607 | 0.017 | R (2.654, z -0.4) | - (3.671, z -22.1) | - (3.569, z -33.0) | R (2.570, z 0.6) | - (3.258, z -13.8) | - (2.677) | 6 |
| M3 type/token | 0.206 | 0.008 | - (0.280, z -4.8) | R (0.266, z -1.9) | - (0.564, z -9.6) | - (0.012, z 24.4) | - (0.080, z 15.6) | R | 1 |
| M4 hapax share | 0.687 | 0.004 | - (0.644, z 4.9) | R (0.601, z 0.9) | R (0.700, z -1.7) | - (0.066, z 82.5) | - (0.544, z 12.3) | R | 5 |
| M5 word length mean | 4.253 | 0.024 | R (4.269, z -0.1) | - (4.899, z -5.1) | R (4.304, z -1.8) | R (4.267, z -0.1) | R (4.184, z 0.5) | R | 9 |
| M6 word length sd | 1.542 | 0.009 | - (5.037, z -5.3) | - (2.132, z -9.0) | - (1.601, z -3.3) | R (1.555, z -0.1) | R (1.555, z -0.2) | R | 7 |
| M7 Zipf slope | -0.649 | 0.013 | - (-0.766, z 5.8) | - (-0.764, z 3.2) | R (-0.620, z -1.3) | - (-0.291, z -9.7) | - (-0.746, z 5.6) | R | 3 |
| M8 doubling ratio vs page shuffle | 1.273 | 0.071 | - (0.063, z 12.8) | - (0.208, z 10.4) | R (1.179, z 0.7) | - (0.979, z 3.6) | R (1.160, z 1.2) | - (1.007) | 5 |
| M9 one-glyph twin adjacency ratio | 1.366 | 0.038 | - (0.569, z 3.5) | - (0.749, z 4.1) | R (1.436, z -0.7) | R (1.266, z 0.2) | R (1.306, z 0.6) | - (0.994) | 5 |
| M10 line-final enriched words | 15 | 0.7 | - (0.1) | - (0.0) | - (0.0) | - (0.0) | - (0.2) | - (0.1) | **0** |
| M11 line-initial enriched words | 17 | 1.8 | - (0.0) | - (0.1) | - (0.0) | - (0.0) | - (21.0, z -2.3) | - (0.0) | **0** |
| M12 qo/o twin pair share | 0.535 | 0.017 | - (0.019) | - (0.029) | - (0.399, z 7.1) | - (0.105) | - (1.000) | R | **0** |
| M13 ch/sh twin pair share | 0.252 | 0.007 | - (0.011) | - (0.020) | - (0.209, z 4.2) | - (0.039) | - (0.000) | R | **0** |
| M14 qo/o twins on page (obs/null) | 0.962 | 0.021 | R | R | - (0.788, z 4.0) | R | R | R | 11 |
| M15 ch/sh twins on page (obs/null) | 0.995 | 0.021 | R | R | R | R | - (n/a) | R | 12 |
| M16 qo/o positional asymmetry | 0.065 | 0.010 | R | R | R | R | - (0.006, z 3.1) | - (0.015) | 12 |
| M17 ch/sh positional asymmetry | 0.103 | 0.011 | R | R | - (0.042, z 4.2) | R | - (n/a) | - (0.020) | 10 |
| M18 slot constraint P1 (obs/null) | 1.034 | 0.005 | - (0.998, z 5.4) | - (1.002, z 5.0) | - (1.010, z 3.5) | - (1.000, z 4.3) | - (0.599, z 47.3) | - (1.003) | **0** |
| M19 slot constraint L1 (obs/null) | 1.011 | 0.007 | R | R | R | R | R | R (flagged) | 20 |
| M20 paragraph-opener once-only share | 0.509 | 0.023 | - (0.177, z 9.8) | - (0.192, z 5.2) | R (0.568, z -1.9; opener rule) | - (0.001) | - (0.010) | - (0.153) | 1 |
| M21 line-first distinctiveness (JS) | 0.141 | 0.008 | - (0.001) | - (0.002) | - (0.003) | - (0.002) | - (0.570, z -20.6) | - (0.003) | **0** |
| M22 line-last distinctiveness (JS) | 0.065 | 0.003 | - (0.001) | - (0.001) | - (0.001) | - (0.001) | - (0.005) | - (0.002) | **0** |
| M23 line-final word-end class ratio (Voynich: g 27.8, m 19.6) | 27.8 | 7.0 | - (1.49) | - (1.57) | - (1.89) | - (1.55) | - (1.17) | - (1.70) | **0** |
| M24 15b battery distance (tau 1.090) | 0 | - | - (1.67) | - (2.07) | - (1.89) | - (1.90) | - (1.44) | R (0.28) | **0** |
| label-vs-text word shape | not measurable | | n/a | n/a | n/a | n/a | n/a | n/a | 0 |

Reading the reproduce marks with care:
- **M14 to M17 are often "reproduced" because the simulator's own spread is wide, not because it fits.** In F1 and F2 only 1-3% of the eligible types have a qo/o or ch/sh twin (M12 and M13 about 0.02, against Voynich's 0.54 and 0.25). The co-occurrence and asymmetry values then rest on a few pairs and vary a lot between seeds. M12 and M13, which these families clearly fail, are the more telling numbers.
- **M19 is reproduced by 20 of 22 settings and by the shuffle.** By the preregistered rule it cannot separate word order from vocabulary, so it is flagged and carries no information.
- **M23:** Voynich's strongest line-final word ends are g (ratio 27.8) and m (19.6), the round-19 line-final class. No simulator goes above 2.1.

## G3 confusion matrix

Held-out seeds 7 to 9 of every setting (66 corpora). Nearest setting centroid on the standardized M1-M23. Rows are the true family, columns the predicted one.

| true \ pred | F1 | F2 | F3 | F4 | F5 |
|---|---|---|---|---|---|
| F1 | 18 | 3 | 0 | 0 | 0 |
| F2 | 0 | 9 | 0 | 0 | 0 |
| F3 | 0 | 0 | 15 | 0 | 0 |
| F4 | 0 | 0 | 0 | 12 | 0 |
| F5 | 0 | 0 | 0 | 0 | 9 |

- **Family accuracy 0.955 (G3 passes, ≥ 0.80).** Setting accuracy 0.742. The errors are mostly between sibling settings: abbr_light and abbr_heavy (4), flat_bede and t9_bede (2), log_nomoon and log (2), grille step and random (2).
- **The only cross-family errors are F1 → F2 (3).** All three are squeeze settings, which shorten words into abbreviation-like units.
- **Leave-one-setting-out family accuracy is 0.850** (secondary). The classifier struggles with an unseen setting in two places. F1 squeeze settings are taken for F2 (squeeze_bede 0.1, squeeze_ital 0.2). F5 log_week reaches 0.0 because its weekday initials break the qo-marker pattern the other two log settings share. At the edges of their parameter ranges, squeezed verbose encoding and abbreviation are therefore not separable on this fingerprint.
- **Voynich's nearest centroid is F5 `log_nomoon`.** This is a resemblance only, not a G4 result. It comes from the line-edge features, where F5 is the only family that is not flat, and F5 still fails those metrics in the opposite direction (too strong).

Figure: `results37/round37_confusion.png`.

## Parameter sweet spots

- **F1 (verbose/squeezed).** The 8-key T9 merge on Bede (`t9_bede`) is best. All letter and T9 settings reproduce h2 (2.61 to 2.66, against ≈ 3.4 for the plain languages). Positional chunks are what make this work: `flat_bede`, without positional variants, reproduces only h2 and M19. Word length works against the family. Verbose settings make words too long and too variable (sd 4-6 against 1.54). Squeezing fixes the mean (`squeeze_ital` 4.03) but breaks h2. Every F1 setting avoids doubling (ratio 0.06 to 0.6), as the source languages do.
- **F2 (abbreviation).** Heavy abbreviation is better than light, and the Gaskell and Bowern scheme is worst. Abbreviation reproduces vocabulary (type/token, hapax) and h1, but not h2 (3.67), and it keeps the language's doubling avoidance (0.21).
- **F3 (self-citation).** The k = 3 line lookback with fresh share 0.10 is best. Fresh share 0.30 is close and better on D (6.57). Every new-generator setting reproduces doubling (1.11 to 1.18 against 1.27) and twin adjacency, and these are the only family settings with qo/o and ch/sh twin shares near Voynich (0.40 and 0.21 against 0.54 and 0.25, still failing). h2 is too high (3.5 to 3.6), because fresh words join slot pieces independently. The original round-23 Timm generator is worse on everything except twin adjacency. The paragraph-opener gallows rule is the only setting anywhere that reproduces paragraph-opener uniqueness (0.57 against 0.51), and it costs other metrics.
- **F4 (grille).** One table per section × Currier cell is best. Grilles reproduce h1, h2, word length mean and sd, and twin adjacency, but vocabulary is far too small (type/token 0.01 to 0.1). The 15b distance explodes for the stepping grilles (23 to 66) because of that vocabulary. Random grille placement brings the 15b distance down to 1.90.
- **F5 (log, known negative).** It reproduces word length and doubling, but fails vocabulary, glyph entropy and every line-edge metric (too strong). It also has the lowest 15b distance of any family (1.44 to 1.62), still above tau.

## Controls

- **Language controls (single corpora, pseudo skeleton).** Bede h2 3.475 (round 10: 3.475). Doubling ratios 0.017 to 0.065 (avoidance, as in round 19). Near-copy adjacency ratios 0.45 to 0.57 (below 1, as in round 10). Substitution-encrypted Bede equals Bede on every word-level metric. All four checks pass. Their 15b distances to Voynich are 1.71 to 1.81, the same range as the simulator families. Full table: `results37/tables.md`.
- **Within-page shuffled Voynich (10 seeds), scored as a family.** It reproduces 11 metrics: h1, type/token, hapax, word length mean and sd, Zipf, M12 and M13 (twin shares), M14 and M15 (page-level), and M19. It fails doubling (1.007), twin adjacency (0.994), M16 and M17 (asymmetry lost), M18 and M20 to M23 (line and paragraph positions), and h2 (see D2). This is the expected pattern. The order and position metrics do measure order, and M19 is flagged.
- **Positive control (planted targets, seed 10 of each setting as the target).** The own family ranks first in 22 of 22. The own setting ranks first in 22 of 22, and reproduces at least 19 of 23 metrics in 18 of 22 (pass at the threshold). The four misses are verbose_bede (18), flat_bede (18), grille_R15_step (17) and log_week (16). Their misses are mostly the noisy M14 to M17. The reproduce/fail table is therefore certified by the preregistered rule.

## Limits

- **The families were built with knowledge of the metrics.** Voynich glyph material feeds F1 to F4. "Reproduces" means "can be made to reproduce", and failing here means "these 22 settings fail". The grid is small. A family could do better with parameters chosen for the failing metrics, for example a line-final word-end rule. That would be an added mechanism, and this round reports it as missing.
- **Ten seeds give a rough sd, and some metrics have wide seed spread** (M14 to M17 in F1, F2 and F4). A wide spread makes |z| ≤ 2 easy, which inflates the reproduce counts of those families. The counts that exclude M14, M15 and M19 are given next to the preregistered ones.
- **sd_V from page-halves is an approximation.** For count metrics (M10, M11) and the max-ratio M23, half-size values are not on the full-size scale. All fails on these metrics are by a wide margin (Voynich 15 or 17 against simulators at 0).
- **Nearest-centroid classification was used, not the ABC random forest in the tournament spec.** The G3 result is for this fingerprint and these settings. It says the families can be told apart, not that a new, unseen parameter region could be.
- **The label metric could not be measured.** The skeleton has no labels, and no family has a label mechanism.
- **No meanings are assigned.** Resemblance on a number is not evidence about content.

## Deviations (2026-11-21)

- **D1.** M23 ratio: shares are add-0.5 smoothed, ((c+0.5)/(n+1)), so that a word end absent from line-middle positions does not divide by zero. This was not stated in the prereg. It changes no pass or fail: every simulator is below 2.2, and Voynich is above 19 for both g and m.
- **D2.** The shuffle control's expected list put h2 (M2) among the shuffle-invariant metrics. That was wrong. `lib10.H2` counts unit transitions across word boundaries, so a word shuffle changes it. Round 10 already showed this: real 2.590 against the within-page null 2.659. The control fails h2 for that reason, not because of a fault in the metric. M14 and M15 (page-level co-occurrence) are invariant under a within-page shuffle by construction. They were not in the prereg's invariant list, and the shuffle reproduces them.
- **D3.** In the first pass, the encrypted-Bede control job crashed, because `lib10.substitution_encrypt` returns (tokens, key). It was fixed and rerun. No other job was affected.
- **D4.** The positive-control rule "≥ 80% of M1-M23" was applied as at least 19 of 23 (share ≥ 0.80).
