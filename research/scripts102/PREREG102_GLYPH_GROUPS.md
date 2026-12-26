> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 102 preregistration: glyph grouping and alternative inventories (issues #181, #169)

Written and merged **before any round-102 Voynich number is computed**: no Voynich crop has been clustered, no Voynich inventory has been scored and no rare-glyph instance has been called when this file is merged. Deviations go in the report's "Deviations" section. Everything is structural: no glyph is given a sound or a meaning, nothing is deciphered, and every grouping is labelled "shape/structure group, not a reading".

Scripts `scripts102/1020-1029_*`, results `results102/`, the corrections list `data102/corrections_candidates.json`.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

(Named hypothesis in section 6: p and t as one sign with a bent leg, and by the same logic f = k.)

## Prior work this round builds on and does not redo

- Round 8 part B: three other carvings S1, S2, S3 (re-carved no controls; review: unreliable). Here the carvings are scored with controls and a null.
- Review 3 (rounds 80-94), problem 1: lib10 writes d+ch, t+ch, s+ch (and p+ch, f+ch) as one unit, which hides prefixed ch-forms. Here the de-carved alphabet is one candidate.
- Round 28: Glen Claston's v101 transliteration paired with ZL gallows (`results28/v101_pairs.json`). Its extra gallows distinctions are tested as splits (section 4).
- Round 92: rotated twins (no twin confirmed). Not redone.
- Font v3 (round 95, agent a92b5753eff9da0a9, branch not merged at prereg time): hand-balanced own-ink crops of the common units from the round-22 alignment on 90 pages (`results95/work/crops/*.pkl`, about 10,800 crops, 32 classes incl. gallows variants and paragraph-initial gallows). **These crops are reused; nothing is re-extracted.** Round 35's boxed ZL odd-glyph occurrences (`results35/crops.npz`) give the crops for rare @-glyphs.
- tools/stroketrace (round 96 tool): not needed for features here; skeletons are computed from the same crops with the round-27 Zhang-Suen thinning.
- Round 100 (modification grammar, prereg only): its edit vocabulary is not rerun; the p/t shape question (section 6a) uses a displacement test here and is coordinated with agent aad7db3f07204c998.

## Data

- Text: corpus 10b, `load_corpus("voynich_running", version="10b")` (35,070 tokens). Base alphabet **B0** = lib10 10b units. Units with fewer than 20 occurrences (the @-glyphs, b, j, u, z, v, and other rare units) are mapped to one class RARE for parts B and 6 (fixed in every inventory); they are the subject of part C.
- Controls from data10: `latin_bede`, `latin_caesar`, `italian_dante`, `italian_prose`, encrypted Latin (`substitution_encrypt(latin_bede, seed=1)`), the Timm-style generated text (`scripts23/sf23/nulls.timm_tokens` on the voynich_running skeleton, seed 8), and token-shuffled Voynich (`shuffle_tokens(..., "within_page", seed=20261117)`). Latin is folded (u/v, i/j) only where the PC needs one alphabet across texts.
- Folds: 5 folds by **page** (pages sorted, assigned by a seeded permutation, seed 102). Every held-out quantity is trained on the other four folds.

## Instruments

### I1: held-out code length of the same text under an inventory (primary statistic for part B)

Every candidate inventory is a model structure for coding **the same underlying word strings**, so all candidates are scored in the same unit: **bits per word token of held-out pages** (lower is better). This removes the trivial reward a merge gets from having fewer symbols.

- Word model: P(w) = lambda P_lex(w) + (1 - lambda) P_char(w); P_lex = relative frequency of the word in the training folds, lambda = N / (N + T) (Witten-Bell; N tokens, T types); P_char = interpolated absolute-discount (Kneser-Ney style, D = 0.75) unit 4-gram with word start/end symbols, over the units of the candidate. The order (4) and D are fixed here.
- **Lossless candidates (carvings)**: the word is re-tokenized under the carving and P(w) is computed over those units.
- **Lossy candidates (merges)**: a merge partition maps units to classes. P(w) = P(class-word) x prod_i P(unit_i | class_i, context_i), where P(class-word) is the word model above on class strings, and the variant model is trained on the training folds with back-off (class, position-in-word {initial, medial, final, sole}, previous class, next class, word line-initial flag, paragraph-first-line flag) -> (class, position, line-initial, para-first-line) -> (class, position) -> (class), add-0.5 smoothing over the class's members, each back-off level used when its context has >= 5 training observations. This is a lossless two-part code of the original text, so a merge wins only if pooling the merged units improves generalization more than the cost of restoring which variant was written.
- Base text for merges: **B1** (B0 de-carved: dch, tch, sch, pch, fch written as letter + ch) so that gallows and d/s merges act on letters consistently; B1 is also scored as a carving.
- Reported per candidate S: bits/word L(S), Delta(S) = L(S) - L(reference) (reference = B0 for carvings, B1 for merges), null mean, sd, z, ratio, empirical rank p and normal p (one-sided, lower is better).

### I2: information carried by a distinction (splits, v101 distinctions, shape sub-clusters, the project owner's modifier)

For a binary or k-ary label on the instances of one class (e.g. "this a was written o" after a merge, "v101 wrote h, not k", "shape sub-cluster 1 vs 2", "bent leg vs straight"):

- **Lexical information** IG_frame = H(label | position features) - H(label | frame, position features), held-out (train folds -> test fold), where frame = the word with the slot replaced by `_`, plus the position features (position in word, word line-initial, paragraph-first-line); add-0.5 smoothing, back-off from frame to position features when the frame has < 2 training occurrences. Distinct letters carry lexical information (a word is spelled one way); free variants and positional variants do not, beyond position.
- **Feature information** MI(label; f | base class) for f in {paragraph first line, paragraph-initial word, line-initial word, line-final word, position in word, section, hand, Currier, word length (1-3, 4-5, 6+ units), next unit, previous unit}, plug-in MI with a Miller-Madow correction.
- Null: the label shuffled among the instances of the same base class (within hand when hand is not the feature), >= 30 seeds (100 for I2 since it is cheap): mean, sd, z.

### Distinct-letter and allograph references (calibration for I2)

- Distinct-letter reference: IG_frame of the label "x or y" on the merged occurrences of random pairs of real units of the same text, frequency-matched (each member within a factor 2 of the frequency of the tested pair's members), 30 pairs.
- Allograph reference: a unit of the same text split at random 50/50 (free variant) and by position (final vs other), 30 seeds each.
- A tested distinction is classed **letter-like** if IG_frame is above the 5th percentile of the distinct-letter reference, **allograph-like** if IG_frame is below the 95th percentile of the free-allograph reference and no feature MI is significant (Holm over the 11 features, p < 0.05 from z), **conditioned variant** if IG_frame is allograph-like and at least one feature MI is significant (named: positional / line / paragraph / hand / section variant), **undecided** otherwise.

## Part A: shape grouping from the ink

- Instances: the font-v3 crops (about 10,800, hand-balanced, hands 1, 2, 3, 5; hand 4 has no aligned text page), each with its EVA label, page, line, box, hand, section and crop flags. Crops flagged clipped/interline/joined or with foreign ink share > 0.3 are kept for clustering but marked; crops of `para_*` (roofed paragraph gallows) are a separate class.
- Features: (1) **image embedding**: the crop cropped to ink, scaled to a 32 x 32 box keeping aspect (aspect ratio kept as a feature), blurred (sigma 1), L2-normalised, then PCA to 40 dimensions fitted on all crops; plus HOG (9 orientations, 8 x 8 cells on the 32 x 32 image) reduced by PCA to 20; (2) **stroke graph**: Zhang-Suen skeleton (round-27 code), spur pruning < 8% of the ink height, then end points, junctions, loops (holes in the ink), skeleton length / ink height, height above and depth below the x-height band (from the round-22 line metrics), width / x-height. All features z-scored; the stroke-graph block weighted equal to the embedding block.
- Clustering, two methods: **k-means** (k from 10 to 60, chosen by the best mean silhouette on a 3,000-crop subsample, 10 restarts, seed 102) and **Ward agglomerative** (same k), plus a **within-letter** 2- and 3-means for split detection.
- Comparison to EVA: contingency table, ARI and NMI of each method against EVA labels. Per EVA letter, **split**: a within-letter 2-means whose silhouette exceeds the 95th percentile of a null of the same letter's crops drawn from a single Gaussian with the letter's mean and covariance (30 seeds), whose bootstrap stability (ARI between splits of two half-samples, 30 resamples) is >= 0.5, and whose split agrees between k-means and Ward (ARI >= 0.5). Each split's two halves are then given to I2 (with the aligned word context of each crop) and to hand/section MI: a split that is only hand (MI with hand significant, IG_frame allograph-like) is "scribal style". **Merge**: a pair of EVA letters whose crops are not separable: 5-fold cross-validated nearest-neighbour (k = 5) accuracy on the pair's crops (balanced) below 0.75, and the pair shares a cluster majority under both methods. The three least separable pairs (by cross-validated accuracy) form the shape-merge set "A-merge" for part B. **Outliers**: crops whose mean distance to their 5 nearest neighbours is above the 99th percentile of their own letter's distribution, and whose nearest cluster has a majority letter other than their label.
- **Positive control (gate A)**: on the real crops, (i) planted merge: the labels of two distinct letters are replaced by one label (pairs o+y, r+s, a+e, d+l, k+t: 5 pairs); success if the within-label 2-means recovers the true letters with ARI >= 0.5 for both methods in >= 4 of 5 pairs; (ii) planted split: the crops of a letter are relabelled at random into two labels (letters a, o, e, y, d); success if the recovered split ARI against the planted halves is <= 0.1 and the pair is called a merge (not separable) in >= 4 of 5. If gate A fails, part A splits and merges are reported as not interpretable, and A-merge is dropped from part B.
- Figure `results102/clusters.png`: contact sheet, one row per cluster (k-means), 12 crops nearest the centroid plus 3 farthest, with the cluster's EVA letter composition.
- Limits stated now: about one aligned crop in five has the wrong label (review 1), so a mixed cluster can be an alignment error; only 90 pages, 66 of them herbal A hand 1 in the round-22 set (the crops are hand-balanced by sampling).

## Part B: alternative inventories

### Candidate sets (fixed now)

Carvings (lossless; I1 against B0):

| id | carving |
|---|---|
| C0 | B0 = EVA corpus 10b (lib10 10b units) |
| C1 | B1 = de-carved: dch tch sch pch fch -> letter + ch (review 3) |
| C2 | round-8 S1: units {ch, sh, ckh, cph, cth, cfh} only (q + o split) |
| C3 | round-8 S2: S1 + {iin, aiin} |
| C4 | round-8 S3: S2 + {qo, eey} |
| C5 | B1 + i-runs counted: ii, iii as units |
| C6 | B1 + e-runs counted: ee, eee as units |

Merges (lossy; I1 against B1):

| id | merge |
|---|---|
| M1 | a = o |
| M2 | r = s |
| M3 | ch = sh |
| M4 | e = c (isolated c) |
| M5 | i-strokes collapsed: on C5's alphabet, i = ii = iii (scored against C5) |
| M6 | k = t, and cth = ckh (gallows by loop form) |
| M7 | p = f, and cph = cfh |
| M8 | t = p, cth = cph (the project owner, section 6) |
| M9 | k = f, ckh = cfh (the project owner, section 6) |
| M10 | t = p and k = f together (the project owner, section 6) |
| M11 | t = f, cth = cfh (alternative pairing) |
| M12 | k = p, ckh = cph (alternative pairing) |
| M13 | look-alike set: a = o, r = s, e = c together |
| M14 | ch family: ch = sh, and the bench gallows cth = ckh = cph = cfh |
| M15 | A-merge: the three least separable letter pairs from part A (dropped if gate A fails) |

v101 (I2 only): each EVA gallows that v101 writes with more than one code at >= 5% share (from `results28/v101_pairs.json`, running text) gives a split label; its IG_frame and feature MI are reported (e.g. k -> h vs k vs W). The v101 text itself is not scored by I1 (it is a different transcription, not a recoding of the same strings).

### Null (per set)

- Merges: random merges with the same number of pairs, each random pair frequency-matched (each member drawn from units of B1 within a factor 2 of the frequency of the member it replaces; pairs disjoint and not the tested pair), >= 30 seeds (30 primary; 100 for M8-M12).
- Carvings: random carvings adding the same number of new multi-unit units, drawn from the 40 most frequent word-internal unit bigrams of the base, >= 30 seeds. C1 removes units, so its null is removing the same number of other multi-letter units chosen at random from {ch, sh, cth, ckh, cph, cfh, qo} (all such draws, at most 21 if fewer than 30 exist; then reported as exact enumeration).
- Holm over the primary family (C1-C6, M1-M15 that are run), on the one-sided normal p of z (lower code length than the null). With 30 seeds the empirical p cannot be below 1/31, so the normal p is primary and the empirical rank is reported next to it.

### Verdict per set

- **Supported**: Holm p < 0.05 **and** Delta(S) <= 0 (codes the text at least as well as the reference) **and** the gain over the reference has the same sign in hands 1, 2 and 3 (each hand's pages as the test fold, the other hands' pages as training; hands 4 and 5 reported, too small to gate).
- **Better than chance, not better than EVA**: Holm p < 0.05 but Delta(S) > 0: the merged units behave more alike than random units of the same frequency, but the distinction still carries information.
- **Not supported**: otherwise.

### Secondary metrics (reported with z against the same null draws; no verdict from them)

Unit conditional entropy H2 on the set's own stream (lib10 definition), word-type count, a lexicon + text description length (types x mean length x log2 |alphabet| + tokens x word entropy), positional sharpness (MI between unit and position in word, divided by unit entropy), line-start / line-end effect (JS divergence of first-unit distribution of line-initial vs other words, and of last-unit distribution of line-final vs other words), Currier A/B separation (JS divergence between A and B unit-bigram distributions, divided by its value under a page-label permutation, 30 permutations), and cross-hand consistency (sd of the per-hand Delta).

### Positive control (gate B) and controls

- **PC-B** on Latin (Bede, Caesar) and a synthetic cipher (encrypted Bede; Italian prose as a further text): the true text T is distorted into D by (1) a free allograph: `a` split into two symbols at random 50/50; (2) a positional allograph: word-final `s` written as a separate symbol (long/round s); (3) a modifier: the first letter of the first word of each paragraph-first line written as a separate "capital" symbol for that letter (one capital per letter); (4) two merges of distinct letters: `u` = `n` and `c` = `t`; (5) scribal noise: 1% of tokens get one letter replaced by a look-alike (c/e, n/u, i/l, r/t). I1 base = D. The true inventory relative to D = merge a1 = a2, s = final-s, capitals = their letters (3 merge groups). Candidate sets: TRUE (all three), each true merge alone, three wrong sets of the same size (a1 = o, e = i, d = l), D as is, and the random-merge null (30 seeds). **Gate B passes** if, in every PC text, TRUE has the lowest bits/word among the candidate sets, TRUE has z <= -3 against its null, every true single merge has Delta <= 0, and no wrong set has Delta <= 0. For merges of distinct letters (u = n, c = t), which cannot be undone from text alone, I2 must recover them as splits: given the true labels with 20% label noise, IG_frame letter-like in every PC text; the random 50/50 split of `a` allograph-like; the capital modifier conditioned (MI with paragraph-first-line significant). If gate B fails, Voynich part B is reported as not interpretable.
- **Controls**: the same candidate machinery on every data10 control (Bede, Caesar, Dante, Decameron, encrypted Bede, Timm, shuffled Voynich): 30 frequency-matched random single-pair merges each; false-support rate (share of random merges called "supported") must be <= 0.10 in each real-language control, else the verdict rule is reported as anti-conservative. Expected: real letters are not mergeable; Timm (letters drawn uniformly from the top 15 in its edits) may show mergeable pairs; shuffled Voynich (word order only) behaves like Voynich in I1 (which ignores word order), as a check that I1 does not use order.

## Part C: "mistakes" (rare glyphs and image outliers)

- Instances: (i) every occurrence in corpus 10b running text (and voynich_all for labels) of a unit with < 20 occurrences (the @-glyphs, b, j, u, z, v, ...); (ii) the part-A outlier crops and the crops whose nearest cluster majority letter differs from their EVA label.
- Score: for an instance in word w at slot j, under the I1 word model trained on all pages except the instance's page, s_g = log2 P(w) with the rare glyph kept as itself (its own unit, training count smoothed), and s_X = log2 P(w[j <- X]) for each common unit X (>= 100 occurrences). LR = max_X s_X - s_g, X* = the argmax, margin = s_X* - s_X(2nd). For image outliers g = the EVA label and the candidates are the 3 nearest shape-cluster majority letters.
- Calls: **likely slip of X*** if LR >= tau and w[j <- X*] is attested on other pages and margin >= 1 bit; **genuine rare sign** if LR < 0 or no candidate word is attested; **undecided** otherwise. tau is calibrated on the PC (below) as the smallest value with a false-slip rate <= 0.10 on real rare letters, then fixed.
- **PC-C**: (a) real rare letters in Latin (Bede and Caesar: k, x, y, z; and h-less Greek loans are not altered) must be called "genuine" or "undecided" (false-slip rate); (b) injected slips: in Italian prose (not used for calibration) and in Voynich itself, 300 random common-letter instances are replaced by a new rare symbol; recall = share called "likely slip of" the true letter. **Gate C**: false-slip rate <= 0.10 on (a) at the calibrated tau and recall >= 0.5 on both (b) texts. If gate C fails, the per-instance calls are reported as not interpretable (the list is still written, flagged).
- Base rate reported: share of common-glyph instances in real Voynich words for which some other common unit gives an attested word (one-edit neighbour density), since a dense neighbourhood makes "slip of X" easy to reach by chance.
- Output: `data102/corrections_candidates.json` (likely slips only; folio, line, word, position, rare glyph, proposed X, LR, margin, attested count, crop file if any, call) and a slips contact sheet `results102/slips.png`. The corpus is not edited.

## Section 6: the project owner's named hypothesis, p = t (bent leg) and f = k, as a modifier test

the project owner: [project hypothesis, see Research Questions in the ledger] Clarification: [project hypothesis, see Research Questions in the ledger] So the model tested is **base glyph + a modifier stroke that adds a signal**, not a free variant. Coordinator's prior check (not a round-102 result, quoted for context): p is 80% on paragraph first lines (which hold 20% of words), f 75%, t 23%, k 17%; 36% of p-word types have a t-twin and 35% a k-twin.

- **6a Shape consistency.** On the font-v3 crops (part A features): the modifier as a displacement in feature space, d1 = mean(p) - mean(t) and d2 = mean(f) - mean(k); consistency = cosine(d1, d2) against a null of cosines between displacements of random letter quadruples (all 4-tuples of distinct common letters, excluding p, f, t, k; and frequency-blind), and the alternative pairing (p - k vs f - t). Also distance: is p nearer to t than to k (mean crop-to-crop distance, and nearest-master on the v3 masters), and f nearer to k than to t, with the left-leg region (left 40% of the crop) masked out, against a label-permutation null within the two letters (100 seeds). Coordinated with agent aad7db3f07204c998 (round-100 edit grammar); if its edit vocabulary is available, the bent-leg edit is also scored there and reported, not gated.
- **6b Function (what the modifier predicts beyond the base letter).** With pairing t-p and k-f: label bent (p, f) vs straight (t, k) on all their occurrences in B1 (bench forms cph/cfh vs cth/ckh as a second, separate base pair); I2 feature MI given the base letter for {paragraph first line, paragraph-initial word, line-initial word, section, hand, word length, next unit, previous unit, position in word}, shuffled-modifier null (100 seeds, within base letter and hand), Holm over features. Same for the alternative pairing (k-p, t-f), reported side by side.
- **6c Same-word test.** Remove the modifier (p -> t, f -> k): do the resulting words match the frames of the base letter? Statistic: JS divergence between the prefix (units before the slot) and suffix (units after) distributions of de-modified p-words and of t-words, and the share of de-modified word types attested as words elsewhere; for t-p, k-p, k-f, t-f. Null: random rare/common pairs (rare member 100-1,000 occurrences, common member >= 2,000; 30 pairs), z. The pairing comparison t-p vs k-p (and k-f vs t-f) is the difference of the two statistics, with a paired bootstrap over pages (1,000 resamples) for its CI.
- **6d Inventory score.** M8-M12 in part B (I1), null of random rare/common pairs (100 seeds; rare member 100-1,000 occurrences, common >= 2,000).
- **PC-6** (gate for section 6): on Latin (Bede), two known modifiers: (i) capitals on paragraph-first-line initials (as PC-B 3) and (ii) an abbreviation bar: in Bede, words ending in -um / -us / -que are written with the final letters dropped and a barred variant of the preceding letter (Cappelli-style suspension: e.g. "dominum" -> "domin" + barred n), for 50% of eligible tokens at random. The method must show: capital modifier -> MI with paragraph-first-line significant (Holm) and largest of the features; bar modifier -> MI with word-final position (position in word / next unit = end) significant and largest; the same-word test (6c) puts de-modified capitals within frames of their base letter (z <= -3 against random pairs) and identifies the right base letter for capitals over a wrong base (the correct pairing wins in >= 90% of bootstrap resamples). If PC-6 fails, section 6 is reported as not interpretable.
- Report: which pairing (t-p vs k-p; k-f vs t-f) wins on 6a, 6c and 6d, by how much, with z and Holm (Holm within section 6 over the 4 pairings x 3 instruments), and what the bent-leg modifier carries (6b), as numbers only.

## Readouts and outputs

- `scripts102/REPORT102_GLYPH_GROUPS.md`: verdict first, the project owner verbatim, controls and gates, the inventory ranking table (bits/word, Delta, null mean/sd, z, p, Holm, verdict), splits/merges/outliers from part A, the slip calls with examples, section 6, deviations, limits.
- `results102/clusters.png` (cluster contact sheet), `results102/slips.png`, `results102/pt_modifier.png`, per-set cluster sheets and JSON in `results102/glyph_groups/` for the workshop dashboard (collection `glyph_group`, coordinated with the workshop UI agent).
- Compute: CPU only, at most 2 threads, nice 10.

## Limits stated in advance

- I1 uses one model family (word-frequency + unit 4-gram mixture); a different model could rank sets differently. The order and discount are fixed here, not tuned on Voynich.
- A merge that is "supported" says the merged units are interchangeable for predicting the text, not that they are one letter in the writer's system; a distinction that is "letter-like" says it carries lexical information, nothing about what it stands for.
- Shape features come from 90 pages and a noisy alignment; image outliers can be alignment errors rather than scribal slips.
- Part C can only propose candidates; whether a form is a slip is a reading of the ink that the dashboard's eye check must confirm.
