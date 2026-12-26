> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 59: do the plants' part counts predict the page's text structure or reading order?

Issues #143 (Test A: counts vs structure; Test B: count as a reading key) and #119 (part counts as quantities). Preregistered in `scripts59/PREREG59_PLANT_COUNTS.md` (PR #258), before any round-59 count or text measure. No decipherment is claimed and no meanings are assigned.

## Verdict

**No count works as a number key. One count tracks one layout measure, and that link is a candidate, not certified.**

| Question | Result | Controls |
|---|---|---|
| Does any count correlate with any text measure? (partial Spearman, 6 counts x 13 measures, 119 pages) | One pair passes the preregistered rule: **roots vs words in the first line**, rho +0.316, raw p 0.0006, Holm 0.047, family-wise 0.035. It holds in the rater-A-only table (+0.317, family-wise 0.033). The other 77 pairs do not survive. | Planted link detected in 100% of runs at noise sd 0 to 3, and 100% with rater noise added. False-positive rate on shuffled page assignment 7.0% (gate 7.5%). The five corpus controls give no family-wise hit (min p 0.56 to 0.86). |
| Does any count equal a text count more often than chance? (exact and +-1 matches, 36 pairs) | No. Best exact: knots == paragraphs, 6.7% vs 4.1% expected (raw p 0.06, family-wise 1.0). Best +-1: stems vs lines in the first paragraph, 11.8% vs 8.1% (raw 0.06, family-wise 1.0). | Planted exact link detected in 100% of runs at sd 0 and 82% at sd 1. |
| Does reading the page keyed by a count (every k-th line or word, k = the count) make the text more predictable? (24 tests) | No. Best: knots with word decimation, p 0.021, Holm 0.51. No key beats the best constant k. Leaves, the count the project owner named, gives p 0.14 to 0.98 across the four modes. | Planted key scrambles recovered in 9 of 9 runs for every mode (z 5.7 to 40). On the unscrambled controls no key wins (min Holm p 0.72 to 1.0). |

The roots vs first-line link looks like page layout, not counting:

- Leaves, flowers and stems all point the same way with the first line (rho +0.25 each).
- Roots also correlates with the second line's word count (+0.21, exploratory).
- It is a rank trend across pages, not a matching number. Roots equals the first line's word count on 5.0% of pages, against 5.1% by chance.

One possible explanation is that a plant drawn wide at the bottom of the page leaves full-width lines at the top. This round does not test that.

## The project owner's words (verbatim)

From #143:

> [project hypothesis, see Research Questions in the ledger]

From #119:

> [project hypothesis, see Research Questions in the ledger]

His workshop notes used as data (table `page_measurements`, author `owner`, opened read-only):

- f1v: [project hypothesis, see Research Questions in the ledger]
- f1v: [project hypothesis, see Research Questions in the ledger]
- f1v, knots: [project hypothesis, see Research Questions in the ledger]
- f2r: [project hypothesis, see Research Questions in the ledger]
- f2r: [project hypothesis, see Research Questions in the ledger]
- f2r: [project hypothesis, see Research Questions in the ledger]
- f2v: [project hypothesis, see Research Questions in the ledger]
- f2v: [project hypothesis, see Research Questions in the ledger]
- f4v: [project hypothesis, see Research Questions in the ledger]
- f4v: [project hypothesis, see Research Questions in the ledger]
- f4v: [project hypothesis, see Research Questions in the ledger]
- f5r: [project hypothesis, see Research Questions in the ledger]
- f6r: [project hypothesis, see Research Questions in the ledger]
- f6r: [project hypothesis, see Research Questions in the ledger]
- f6r: [project hypothesis, see Research Questions in the ledger]
- f6v: [project hypothesis, see Research Questions in the ledger]
- f6v: [project hypothesis, see Research Questions in the ledger]
- f7r: [project hypothesis, see Research Questions in the ledger]
- f7r: [project hypothesis, see Research Questions in the ledger]
- f8r: [project hypothesis, see Research Questions in the ledger]
- f8r: [project hypothesis, see Research Questions in the ledger]
- f8v: [project hypothesis, see Research Questions in the ledger]
- f9r: [project hypothesis, see Research Questions in the ledger]
- f9r: [project hypothesis, see Research Questions in the ledger]

## Step 1: part counts

### Sources

- **The project owner:** 11 pages (f1v, f2r, f2v, f4v, f5r, f6r, f6v, f7r, f8r, f8v, f9r). For each field the latest non-null entry is used, with the note rules fixed in the prereg: roots from his "root stems" notes, "no knots" = 0, f4v leaves 29, f7r petals 8.
- **Rater A:** all 119 herbal pages (`results59/counts_raterA.json`).
- **Rater B:** a random 20% (24 pages, `random.Random(5900)`), counted blind to rater A (`results59/counts_raterB.json`).

The primary table uses the project owner's count where he gave one and rater A's otherwise:

| Part | From the project owner | From rater A |
|---|---|---|
| leaves | 10 | 109 |
| flowers | 11 | 108 |
| roots | 9 | 110 |
| knots | 6 | 113 |
| petals | 1 | 118 |
| stems | 0 | 119 |

Raters A and B were separate Claude agent instances (Sonnet). Each saw only the protocol and one page image at a time, at 1,600 px. The count files were written and hashed before the text-measure script first ran: A `321ad64f…2302`, B `4a4e8628…12f6` (full hashes in `results59/counts.json`).

### Counting protocol

Both raters got the same text, word for word (`results59/counting_protocol.txt`). Count the drawing only, never the writing.

- **leaves:** separately drawn leaves, counted once at the stem or root crown. A compound or lobed leaf on one stalk counts as ONE leaf.
- **flowers:** heads, buds, bulbs, berry clusters and seed heads, coloured or not.
- **petals:** outer petals on the largest clearly drawn flower.
- **roots:** root branches leaving the crown. An unbranched taproot is 1.
- **stems:** main aerial stems.
- **knots:** knots, rings, bands or nodes on stems or roots.
- **draw_share:** the drawing's share of the written-on area, in tenths.
- The rater also flags rough fields and adds a note where the unit is ambiguous.

### Agreement (`results59/agreement.json`)

Rater A vs rater B on the 24 shared pages:

| Part | ICC(2,1), log1p | weighted kappa (cap 10) | Spearman | exact | +-1 | label |
|---|---|---|---|---|---|---|
| leaves | 0.71 | 0.80 | 0.81 | 38% | 54% | moderate |
| flowers | 0.96 | 0.96 | 0.96 | 67% | 83% | good |
| petals | 0.77 | 0.78 | 0.73 | 79% | 79% | good |
| roots | 0.93 | 0.95 | 0.94 | 50% | 79% | good |
| stems | 0.96 | 0.97 | 0.93 | 83% | 92% | good |
| knots | 0.73 | 0.70 | 0.77 | 88% | 92% | moderate |
| draw_share | 0.72 (raw ICC) | - | 0.51 | 88% within 0.1 | - | moderate |

No part is poor, so none carries the "weak count" label.

The leaf disagreement is mostly about the unit. On a few pages rater B counted leaflets or tufts as leaves (f21r 400, f4r 100), so B averaged 28.7 leaves per page against A's 15.2. The ranks still agree (Spearman 0.81), so rank-based tests lose little.

Rater A against the other counts available:

| Compared with | Part | Pages | ICC, log1p | Spearman | Label |
|---|---|---|---|---|---|
| The project owner | leaves | 10 | 0.996 | 0.99 | good |
| The project owner | flowers | 11 | 0.89 | 0.90 | good |
| The project owner | roots | 9 | 0.96 | 0.98 | good |
| The project owner | knots | 6 | 0.00 | - | poor |
| round 21 | leaves | 37 | 0.63 | 0.63 | moderate |
| round 21 | knots | 37 | 0.97 | 0.87 | good |
| round 21 | flowers | 37 | 0.09 | 0.19 | poor |

- Knots vs the project owner: rater A gave 0 on all 6 pages; the project owner gave 4 on f5r and 2 on f4v.
- Flowers vs round 21: round 21 counted only blue or red painted flowers, while this round also counts uncoloured heads, so the two use different units.

Primary counts across the 119 pages:

| Part | median | max | pages with 0 |
|---|---|---|---|
| leaves | 10 | 150 | 2 |
| flowers | 3 | 46 | 7 |
| petals | 0 | 30 | 61 |
| roots | 5 | 40 | 1 |
| stems | 1 | 17 | 0 |
| knots | 0 | 18 | 96 |

## Step 2: text measures (`results59/text_measures.json`)

Corpus 10b `voynich_running`, herbal pages only: 10,814 tokens. Thirteen measures per page:

| Code | Measure |
|---|---|
| M1 | paragraphs |
| M2 | lines |
| M3 | words |
| M4 | words per line |
| M5 | words per paragraph |
| M6 | lines in the first paragraph |
| M7 | words in the first line |
| M8 | gallows units |
| M9 | p/f gallows units |
| M10 | line-initial prefix share: share of lines that start with a round-51 prefix (s, d, t, o, sh), counting lines that are not paragraph-first and have at least 3 words |
| M11 | same first unit on consecutive lines (first-glyph alternation at lag 1) |
| M12 | word types |
| M13 | glyph units |

Medians: 2 paragraphs, 12 lines, 89 words, 7.25 words per line, 44 gallows, prefix share 0.50. No measure needed imputation.

Covariates: log image pixel area, rater A's draw share, and hand x Currier (1A 91 pages, 2B 20, 3B 2, 5B 6).

## Step 3: results

### A1: partial Spearman (`results59/testA.json`)

Null: 10,000 permutations within hand x Currier strata. The 95% point of the null maximum |rho| over the 78 pairs is 0.308.

- 9 of 78 pairs have raw p < 0.05, against about 4 expected by chance.
- 1 pair survives Holm and the max statistic.
- Across all 78 pairs, the rho values from the primary table and the rater-A-only table correlate at 0.99.

| Count | Measure | rho | raw p | Holm | family-wise | rho, rater A only |
|---|---|---|---|---|---|---|
| roots | words in first line (M7) | **+0.316** | 0.0006 | **0.047** | **0.035** | +0.317 (family-wise 0.033) |
| leaves | words per line (M4) | +0.268 | 0.005 | 0.41 | 0.20 | +0.274 |
| leaves | M7 | +0.249 | 0.006 | 0.46 | 0.34 | +0.250 |
| flowers | M7 | +0.258 | 0.007 | 0.50 | 0.27 | +0.243 |
| stems | M7 | +0.249 | 0.007 | 0.53 | 0.35 | +0.249 |
| leaves | lines in first paragraph (M6) | -0.175 | 0.06 | 1.0 | 0.96 | -0.177 |
| leaves | lines (M2) | -0.170 | 0.07 | 1.0 | 0.97 | -0.170 |
| leaves | words (M3) | -0.105 | 0.27 | 1.0 | 1.0 | -0.10 |
| leaves | gallows (M8) | -0.099 | 0.30 | 1.0 | 1.0 | -0.10 |
| leaves | paragraphs (M1) | +0.028 | 0.78 | 1.0 | 1.0 | +0.030 |
| roots | lines | +0.111 | 0.23 | 1.0 | 1.0 | +0.096 |
| knots | lines | +0.050 | 0.60 | 1.0 | 1.0 | +0.074 |
| petals | lines | +0.034 | 0.71 | 1.0 | 1.0 | +0.034 |
| flowers | paragraphs | +0.010 | 0.92 | 1.0 | 1.0 | +0.014 |

Reading f4v's leaves as 67 (the sum of the per-vine entries) instead of 29 changes nothing: the top pair is still roots vs M7.

Round 21 saw leaves vs words in the first line at +0.45 on 37 hand-counted pages, not significant. Here leaves, flowers and stems all go the same way, and roots passes the preregistered rule.

**Exploratory, not preregistered** (`results59/explore_m7.json`). Partial rho with the same covariates:

| Count | M7 | M7, words per line also controlled | words per line | 2nd line words | 1st line glyphs |
|---|---|---|---|---|---|
| roots | +0.32 | +0.37 (p 0.0001) | -0.04 | +0.21 (p 0.02) | +0.23 |
| leaves | +0.25 | +0.15 (p 0.11) | +0.27 | +0.24 | +0.33 |
| flowers | +0.26 | +0.30 | -0.02 | +0.15 | +0.24 |
| stems | +0.25 | +0.19 | +0.19 | +0.16 | +0.24 |

- Roots vs the first line is not a general line-length effect: roots vs words per line is -0.04.
- It is not specific to the first line either: the second line also tracks roots.
- It appears in both Currier A (raw rho +0.24, 91 pages) and Currier B (+0.47, 28 pages).

This fits a layout effect at the top of the page, which this round does not test.

### A2: exact and +-1 matches

Null: 10,000 page shuffles. No pair reaches family-wise p < 0.05 under either rule.

| Count | Target | Rule | Rate | Chance | raw p | family-wise p |
|---|---|---|---|---|---|---|
| knots | paragraphs | exact | 6.7% | 4.1% | 0.06 | 1.0 |
| petals | lines | exact | 3.4% | 1.4% | 0.08 | 1.0 |
| leaves | lines in first paragraph | exact | 5.0% | 4.9% | 0.54 | 1.0 |
| leaves | paragraphs | exact | 5.0% | 5.3% | 0.63 | 1.0 |
| roots | words in first line | exact | 5.0% | 5.1% | 0.58 | 1.0 |
| leaves | lines | exact | 1.7% | 3.5% | 0.93 | 1.0 |
| stems | lines in first paragraph | +-1 | 11.8% | 8.1% | 0.06 | 1.0 |
| leaves | words in first line | +-1 | 17.6% | 14.1% | 0.13 | 1.0 |

On the rater-A-only table, the smallest family-wise p is 0.48 for exact matches and 0.53 for +-1.

### B: count as a reading key (`results59/testB.json`)

- **Reference:** the herbal text in its original order has nwce 3.344 bits. Its 30 within-page shuffles give mean 3.399, sd 0.0057, so z -9.7 and ratio 0.984.
- **Score check:** round 49's `Corpus.nwce` was checked equal to `lib10.next_word_cond_entropy`.
- **Statistic:** G = nwce(original) - nwce(keyed). Positive G means the keyed order is more predictable.
- **Null:** 10,000 shuffles of the keys across pages.

G per key and mode, with p in brackets:

| Key | Pages keyed (k >= 2) | line_fwd | line_inv | word_fwd | word_inv |
|---|---|---|---|---|---|
| leaves | 114 | +0.0076 (0.14) | +0.0006 (0.49) | -0.052 (0.68) | -0.064 (0.98) |
| flowers | 84 | -0.0002 (0.90) | -0.0024 (0.46) | -0.039 (0.21) | -0.042 (0.20) |
| petals | 58 | -0.0001 (0.79) | +0.0035 (0.15) | -0.030 (0.18) | -0.032 (0.21) |
| roots | 97 | +0.0090 (0.14) | -0.0037 (0.78) | -0.051 (0.76) | -0.046 (0.21) |
| stems | 43 | +0.0038 (0.35) | +0.0029 (0.03) | -0.027 (0.49) | -0.028 (0.31) |
| knots | 15 | +0.0033 (0.09) | -0.0017 (0.84) | -0.003 (0.02) | -0.005 (0.05) |

- The smallest Holm p is 0.51 (knots, word_fwd).
- Every word-keyed order makes the text less predictable (negative G). The knots "wins" are only smaller losses: knots keys 15 pages, and a constant k loses more.
- No line-keyed order reaches the best constant k (line_fwd at k = 2, G 0.0109). Any line decimation moves nwce by +0.004 to +0.011 bits, whether the key is the page's own count or not. This fits round 51's finding of no dependence across the line break.

## Controls

### Positive controls

- **A1, planted link** (lines = leaves + round(N(0, sd)), 200 replicates per setting): detected in 100% of runs at sd 0, 1, 2 and 3. With count noise the size of the rater A-B disagreement added (sd of log ratio 0.77), detected in 100% at sd 1 and 2. Gate (>= 80% at sd 2): passed.
- **A2, planted link:** exact matches detected in 100% of runs at sd 0 and 82% at sd 1; +-1 matches detected in 0% at sd 2 and 3. Gate (sd 0): passed. Exact matching has no power once the noise reaches sd 2.
- **B, planted key scrambles:** Bede, Dante and encrypted Bede at offsets 0, 5,000 and 10,000, scrambled with each of the 4 modes using the real leaves counts. The key was recovered in 9 of 9 runs for every mode (p 0.0005, z 5.7 to 40). Gate passed. Encrypted Bede gives the same numbers as Bede, as it must: a substitution cipher leaves word-pair statistics unchanged.

### Negative controls

**Shuffled page assignment** (200 replicates): A1 family-wise false-positive rate 7.0%, A2 exact 6.5%, both within the 7.5% gate. The A1 rate is close to the gate, so a single family-wise p around 0.035, like the roots pair, is weaker evidence than it looks.

**Corpus controls on the herbal skeleton**, A1 on M10 to M13 only (M1 to M7 are identical to Voynich by construction):

| Corpus | min family-wise p | pairs with raw p < 0.05 (of 24) |
|---|---|---|
| Voynich | 0.56 | 1 |
| Bede | 0.81 | 0 |
| Dante | 0.76 | 0 |
| encrypted Bede | 0.81 | 0 |
| Timm-style fake | 0.63 | 2 |
| shuffled Voynich | 0.86 | 0 |

**Test B on the unscrambled controls:** min Holm p is 0.72 for Bede, 1.0 for Dante, 0.72 for encrypted Bede, 1.0 for Timm and 1.0 for shuffled Voynich. No key wins on any control.

The shuffled-Voynich and Timm controls cannot check the roots vs M7 pair itself, because M7 belongs to the skeleton and is identical to Voynich in both.

## The project owner-only pages (descriptive, no inference)

| Page | leaves | flowers | roots | knots | paragraphs | lines | lines per paragraph | words in first line |
|---|---|---|---|---|---|---|---|---|
| f1v | 26 | 1 | - | 0 | 2 | 10 | 4, 6 | 9 |
| f2r | 6 | 3 | 6 | 0 | 2 | 13 | 7, 6 | 6 |
| f2v | 1 | 1 | - | 0 | 2 | 8 | 4, 4 | 8 |
| f4v | 29 (vines 6/12/20/29) | 1 | 6 | 2 | 2 | 14 | 6, 8 | 6 |
| f5r | 9 | 1 | 4 | 4 | 2 | 7 | 4, 3 | 9 |
| f6r | 3 | 4 | 8 | - | 1 | 14 | 14 | 9 |
| f6v | 5 | 7 | 14 | 0 | 2 | 21 | 5, 16 | 10 |
| f7r | - | 1 | 2 | - | 2 | 10 | 5, 5 | 7 |
| f8r | 2 | 0 | 5 | - | 3 | 21 | first 8 | 9 |
| f8v | 19 | 4 | 3 | - | 2 | 17 | 11, 6 | 9 |
| f9r | 13 | 9 | 4 | - | 2 | 10 | 5, 5 | 10 |

Some single pages show matches:

- f2r: the project owner's 6 leaves and 6 root arms equal the 6 words of the first line and the 6 lines of the second paragraph.
- f4v: his first vine (6 leaves) equals the 6 lines of the first paragraph, and the 6 root vines equal the 6 words of the first line.

Across all 119 pages these matches occur at chance rates:

- leaves == lines in the first paragraph: 5.0% of pages (chance 4.9%);
- roots == words in the first line: 5.0% (chance 5.1%).

On f1v the left-vine colour sequence alternates y,g over 9 leaves. The page has 10 lines, whose first units are k y d d p ch qo o sh t, which show no matching two-way alternation. This is one page and was not tested.

## Limits

- **The leaf unit is unstable on compound, scaly and many-leaflet plants** (f4r, f11r, f11v, f13v, f21r, f45v). Rater A sometimes counted scales or leaflets despite the one-leaf-per-stalk rule, and rater B did so on other pages. Rank tests absorb much of this; exact matches do not.
- **Both raters are instances of the same model family**, so their errors may be correlated, and their agreement is an upper bound. The project owner's counts agree with rater A on leaves, flowers and roots (ICC 0.89 to 0.996 on 9 to 11 pages), which is some outside check.
- **Draw share is a rough proxy for text area** (A-B ICC 0.72).
- **Exact matching has little power.** It finds matches only when the counts are almost noiseless (82% at sd 1, 0% at sd 2). Its family-wise statistic is driven by pairs with high base rates (knots is 0 on 96 pages), which makes it less sensitive to rare coincidences.
- **Test B covers only decimation keys** (every k-th line or word, and the inverses). Round 21 tested 27 plant-keyed variants and also found none.
- **Petals and knots carry little information**, because they are 0 on most pages (61 and 96).
- **Per-vine counts and colour sequences exist for one or two pages**, too few to test.

## Deviations

1. The A1 and A2 controls compare each replicate with the 95th percentile of the real data's family-wise null, instead of running a fresh 10,000-permutation null for each replicate. Row permutation leaves the null unchanged, so this is equivalent up to Monte Carlo error.
2. Test B's corpus controls and planted runs used 2,000 key shuffles each. The prereg did not fix this number; Voynich used 10,000.
3. Script 596 (roots vs first line with line length controlled, second line, Currier split) was not preregistered. It is labelled exploratory.
4. One rater-A agent opened four images outside its batch (f17v to f20v) by mistake, three of them rater-B pages. Rater A is not meant to be blind to rater B, so blinding was not broken. Rater B read no other count file.

## Files

- **Scripts:** `scripts59/common59.py`, `591_counts.py`, `592_text.py`, `593_testA.py`, `594_testB.py`, `596_explore_m7.py`.
- **Results:** `results59/counts_raterA.json`, `counts_raterB.json`, `counting_protocol.txt`, `counts.json`, `agreement.json`, `text_measures.json`, `testA.json`, `testB.json`, `explore_m7.json`, plus the run logs.
