> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 24b preregistration: does bath water get worse downstream?

Written 2026-11-21, before any measurement on the bath pages. Deviations go in a dated "Deviations" section.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Rule taken from the project owner

Flow is downward: a pool's downstream rank is its vertical position on the page (lower = further downstream). Pages are the biological (balneological) section in `data/eva_words.jsonl` (section `biological`), using the page images in `library/manuscripts/voynich/source/`.

## Measurement

1. Water regions: connected regions of blue or green paint (data24 paint classes, same thresholds) with area ≥ 0.2% of the page, excluding regions touching the page edge. Each region gets: vertical centroid (0 top to 1 bottom), blue share, green share, mean hue, mean lightness.
2. Per page, Spearman correlation between vertical centroid and (a) green share minus blue share ("greener"), (b) darkness (1 - lightness). Pages with fewer than 4 water regions are skipped.
3. Pooled statistic: mean of per-page correlations.

## Null and pass rule

- Null: within each page, permute the colour values among that page's water regions (10,000 permutations), recompute the pooled mean.
- **Holds** if the pooled mean for "greener downstream" exceeds the null at one-sided p < 0.01. Darkness is reported with the same null but, because copper green can darken with age (McCrone: copper green; data/results24/browned_green.json), darkness alone is never read as "worse water". Greener-downstream holding within blue-only and green-only regions separately (hue drift within each class) is reported too.
- Positive control: synthetic pages: real balneological page images with a planted downstream colour gradient of the observed effect size range; the method must detect a gradient of 0.3 correlation in ≥ 80% of 100 synthetic runs, and flag < 5% of runs with no planted gradient. If it fails, the result is reported as uninformative.

## Not claimed

No meaning for the water, figures or text. A pass says paint colour changes with height on these pages, which fits the project owner's reading but also fits an artist's habit (e.g. painting top pools first with fresh pigment).

## Follow-ups (need tagging, not part of this run)

Items per figure vs flow rank (#125 comment of 2026-11-21); text near low vs high pools.
