> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 28 pre-registration: gallows variants (left hook / flat bar / loop)

Written and committed before any variant statistic on Voynich crops was computed. Issue #169.

## The owner's questions (verbatim)

the project owner, on the f66r left-margin column: [project hypothesis, see Research Questions in the ledger]

the project owner, refining it: [project hypothesis, see Research Questions in the ledger]

the project owner, on the column: [project hypothesis, see Research Questions in the ledger]

the project owner, earlier (#169): [project hypothesis, see Research Questions in the ledger]

## What EVA already separates

Sources: L. F. Davis, "Voynich Paleography", Voynich 2022 keynote (`ledger/sources/ceur_voynich2022/keynote2.txt`), and D'Imperio as quoted by Timm 2014 (`ledger/sources/timm_2014_arxiv/paper.txt`). EVA tells the four gallows apart by two features only:

| EVA | legs (tall verticals) | loops |
|---|---|---|
| k | 2 | 1 |
| t | 2 | 2 (extra loop at the upper left) |
| f | 1 | 1 |
| p | 1 | 2 |

Bench gallows (cth, ckh, cph, cfh) are the same four with a `c...h` bench drawn through them.

EVA has no code for the *shape of the left-side stroke* when that stroke is not a closed loop. On f66r, ZL reads lines 30, 31 and 36 of the margin column all as `f`; at full resolution (viewed while writing this plan) line 30 has a straight bar to the left of the stem, line 31 a curved hook descending to the left, and line 36 a short straight bar. So the question has two parts:

1. Is a hooked one-loop gallows (open left stroke) a separate symbol from a flat-bar one-loop gallows, or a different execution of the same symbol?
2. Is the boundary between one loop and two loops (f/p, k/t) itself sharp in the images, or are there intermediate forms (open hooks) that the transcription forces into one bin?

Prior knowledge that favours penmanship, stated now: Davis separates scribes partly by the k cross-stroke ("Is the cross-bar bowed or is it horizontal?"; Scribe 2 "uses a horizontal, straight crossbar ... indicating a lift of the pen"). D'Imperio (f57r) found single- and double-looped forms in the same repeated sequence and judged them "functionally the same". Neither settles the f66r case; both make hand a required term in the base model.

## Data

- Crops: every reference gallows (k, t, p, f, cth, ckh, cph, cfh) on the 90 pages whose lines round 17 mapped. `scripts28/281_extract_gallows.py` aligns the round-22 image glyph pieces (`results22/transcription_auto.json`) to corpus-10b units with the round-22 many-to-many aligner (`tools/glyphs/align.py`, trained on all mapped lines exactly as `scripts22/223`), takes the union box of the image pieces aligned to each gallows, and re-cuts it from the full-resolution deskewed darkness map (`results17/cache/dark/`), not from the 56x56 round-22 store (x-height 16 px there; a hook is a few pixels). 4,425 crops: k 1,882, t 1,453, cth 371, p 300, ckh 227, f 100, cph 70, cfh 22. This extraction was run before this plan was written, and I looked at 24 random crops each of p, f, k, t plus the f66r and f66v examples to design the feature. No feature value or hook statistic was computed.
- Context per crop: page, line, hand (1-5), Currier language, previous and next unit in the word (`#` at word edges), word, position of the gallows in the word, word index in the line, line-initial / line-final word, first line of the paragraph.
- f66r, f66v, f75v, f76r, f49v are not among the 90 mapped pages. Their examples and single-symbol columns are cropped directly from `library/manuscripts/voynich/source/` and treated as **descriptive only** (no test).

## The feature (image measurement)

Per crop, at full resolution:

1. Ink mask: darkness > max(0.35 x 99th percentile of the crop, 25); components smaller than 0.02 x (crop height)^2 / 16 dropped.
2. Gallows component: the 8-connected component (after a 3x3 closing) with the largest vertical extent.
3. Stem: in the lower 45% of that component's box (below the loops), columns whose ink run covers at least 60% of those rows; the leftmost group of such columns is the left stem, its centre `xs`, its width `sw`. Legs = number of separate such column groups (1 or 2+).
4. Loops: holes of the component (contour hierarchy) with area >= 1.5 sw^2. Loop count = number of holes. A *left loop* is a hole whose centroid is left of `xs + sw` (one-leg forms) or left of the second stem's centre (two-leg forms) — i.e. any hole other than the main right-hand loop.
5. Left element = component ink left of `xs - sw` (one-leg forms) or the part of the component above the x-height band and left of the left stem (two-leg forms):
   - **none**: fewer than 4 sw^2 pixels, or horizontal extent < 1.5 sw;
   - **loop**: a left loop exists;
   - **bar**: otherwise, if the principal axis of the left-element pixels is within 30 degrees of horizontal, the axis ratio sqrt(lambda2/lambda1) < 0.35, and its far (left) end is not lower than its stem end by more than 0.15 x component height;
   - **hook**: otherwise.
   
   The numeric thresholds above are the starting values. They may be changed **only** on a tuning sample (below) and are then frozen in `scripts28/282_feature.py` before the held-out sample is scored.

### Validation of the feature (by eye)

- I label crops by eye into none / bar / hook / loop / unreadable and also record loop count (1, 2, unreadable). Labels are recorded in `results28/eye_labels.json` with the crop id, and made before the feature's value for that crop is shown to me.
- Tuning sample: 60 crops (stratified: 20 p/f, 20 t, 20 k). Held-out sample: at least 100 further crops (stratified: 40 p/f, 30 t, 30 k), labelled blind like the tuning sample and scored only after the thresholds are frozen.
- Reported on the held-out sample: confusion matrix, Cohen's kappa (4-way), and precision / recall of each binary outcome used below.
- **Feature passes** if 4-way kappa >= 0.60 and, for every binary outcome used in a verdict, precision and recall >= 0.75. If it fails, the tests are still run and reported, but no letter can get the verdict "distinct variant" or "penmanship": all become "undetermined (feature not validated)".

## Questions and tests

Letters analysed: k, t, p, f. Bench forms are measured and reported descriptively only (the bench stroke runs through the left side of the gallows, so the left-element feature is not meaningful there). Crops unreadable by the feature (no stem found) are dropped and counted.

**Q1. Frequency.** Per letter: share of each left element, share of loop counts, with 95% Wilson intervals. Per letter x hand table.

**Q2. Penmanship model.** Outcome per letter: the left-element class, with classes under 5% of that letter merged into "other"; letters left with one class are not tested. Base model: multinomial logistic regression (scikit-learn, L2, C = 1.0, lbfgs) on page dummies (which nest hand), relative word position in the line (word index / (words - 1)), line-initial word, line-final word, relative line position on the page. Reported: held-out log-loss gain of page+position over the intercept, and of hand alone over the intercept, each against a null of labels shuffled across the whole letter (1,000 permutations).

**Q3. Variant model.** Full model = base + context: previous unit, next unit (each: categories with >= 10 tokens of that letter, rest "other"), word identity (words with >= 5 tokens of that letter, rest "other"), position in the word (initial / medial / final / alone), first line of paragraph. Statistic: held-out gain = mean log-loss(base) - mean log-loss(full), 5-fold cross-validation stratified by page, folds fixed (seed 20261121). Null: hook labels permuted **within page** (preserves page and hand rates, breaks any link to context), 1,000 permutations, folds unchanged. One-sided p = (1 + #null >= real) / 1,001.

Within-hand check: the same test inside each hand that has >= 60 crops of the letter with at least two outcome classes of >= 10 crops each.

**Q4. Second reference: Glen Claston's v101 transliteration** (`ledger/sources/voynich_nu_transliterations/GC2a-n.txt`, IVTFF 2a; downloaded from voynich.nu while writing this plan). Zandbergen says v101 "distinguishes between several variants of characters that were considered to be one and the same in all previous alphabets". Before this plan was written I looked only at v101's code for the f66r column (lines 30 `u`, 31 `w`, 36 `w`; ZL `f f f`) and f66v line 1; no v101 frequency or context statistic.
- Pairing: v101 and ZL lines with the same locus and the same number of words; within a word, gallows paired in order when both sides have the same number of gallows-type symbols (the set of v101 gallows codes is taken from the v101 alphabet tables: every code drawn as a tall-stemmed loop glyph, listed in the script). Report the ZL letter x v101 code table book-wide, and the v101 code frequencies.
- Feature check: on the mapped-page crops that get a v101 code, crosstab of the image left-element class against the v101 code within each ZL letter (Cramer's V, with a 1,000-permutation null within ZL letter).
- Variant test on v101 labels (text only, book-wide, much larger n than the images): for each ZL letter, outcome = the paired v101 code (codes < 5% merged into "other"); the same Q2/Q3 models and the same within-page permutation null; verdict words as below but labelled "v101 labels", reported next to the image verdict, not replacing it.

## Verdict rule (per letter, fixed now)

- **distinct variant**: Q3 p < 0.01 on all hands pooled, AND the within-hand test has gain above its null at p < 0.05 in at least two hands, AND the controls pass, AND the feature passes.
- **penmanship**: Q3 p >= 0.05, AND hand or page explains the outcome (Q2 gain over intercept at p < 0.01), AND controls and feature pass.
- **undetermined**: anything else (including Q3 p between 0.01 and 0.05, Q3 significant in fewer than two hands, or no hand/page structure and no context structure).

The answer to the project owner's f/p question is the verdict for f and p; k and t are reported alongside.

## Positive and negative controls (run before reading the Voynich verdict)

Built from real crops whose feature says the left element is present (bar, hook or loop), pooled over k, t, p, f, with letter added to the base model:

- **Context control (must be called "distinct variant")**: on a copy, erase the left element (set to background every component pixel left of the stem / the left loop region) with probability 0.6 when the next unit is the pool's most frequent next unit, and 0.1 otherwise (seed 1). Re-run the feature on the edited images, then the full Q3 test with outcome "left element present / absent". Pass = pooled p < 0.01 and within-hand p < 0.05 in >= 2 hands.
- **Penmanship control (must NOT be called "distinct variant")**: on a copy, erase with a page-specific probability drawn uniformly from [0, 0.6] (seed 2), same edit, same test. Pass = pooled p >= 0.01.

If either control fails, the method is reported as failed and no Voynich verdict is given.

## Descriptive extras (no test)

- f66r: the margin single-symbol column (owner question: [project hypothesis, see Research Questions in the ledger]), every symbol cropped at full resolution in order with its ZL line number and reading (`results28/f66r_column_shapes.png`, `.json`), shape class per symbol (left element + loop count, by eye, and by the feature where it applies), and repeats counted two ways: by ZL letter and by shape class (plus v101's reading of each symbol). Same for the single-symbol columns of f76r, f75v and f49v if they can be cut cheaply.
- f66v line 1: the four tall gallows (two with two loops, two with one loop and a flat bar), with their ZL readings, to show whether the flat-bar / two-loop difference is the EVA f/p difference or cuts across it. (Already seen while writing this plan: ZL line 1 is `okeodof.sheod.ychoopy.opch...sheefy`; the two one-loop flat-bar gallows are the two `f`s, the two two-loop ones are the two `p`s; v101 writes the flat-bar ones `u` and the two-loop ones `j`. So on this line the difference is the EVA f/p difference.)
- In the f66r column the hooked and flat-bar forms are adjacent (lines 30, 31). If the column is a list of letters, listing one letter twice in a row would be odd; this is recorded as context, not as evidence.
- Example sheet `results28/hook_examples.png`: each left-element class for each letter, plus the f66r crops.

## Limits known in advance

- f is rare on the mapped pages (100 crops, mostly hands 1 and 2); the f test may be underpowered, in which case the verdict will be "undetermined".
- The alignment is noisy (round 22: 62% of reference units have a 1:1 image partner); a crop may contain the wrong glyph. The eye-labelled sample measures how often.
- The usual text controls (Bede, Dante, encrypted Latin, generated, shuffled) do not apply to an image measurement; the controls are the synthetic ones above and the within-page permutation null.
