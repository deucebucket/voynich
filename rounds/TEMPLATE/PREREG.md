# Preregistration c<NNN>: <short title>

- Proposed in: issue #<n> (link)
- Author(s): <GitHub handle(s)>
- Date merged (filled in by the maintainer): <YYYY-MM-DD>

## Question

One or two sentences. Quote the hypothesis exactly as stated in the proposing issue.

## Prior rounds

Which project rounds touch this question (see `rounds/INDEX.md` and `research/hypotheses/convergence.md`)
and why this test is not a rerun of one of them.

## Data

Corpus and version (e.g. `lib10.load_corpus("voynich_running", version="10b")`), which pages/sections,
which units (words, glyphs, lines). Inclusion and exclusion rules, fixed now.

## Statistic

Exact definition. Reuse a metric from `research/scripts10/lib10.py` where one exists.

## Controls (rule 1, 5)

Bede, Caesar, Dante, Decameron, substitution-enciphered Latin, generated imitation, shuffled Voynich,
same size and same segmentation. Expected behaviour of each control, stated before running.

## Positive control (rule 2)

What is planted, at what strength, and the detection rate the test must reach (e.g. at least 90% of 30
seeds) for the round to be interpretable.

## Null (rule 3, 10)

Shuffle scheme (within line / within page / ...), number of seeds (at least 200 for the main statistic),
permutations for p-values (at least 1,000), multiple-comparison correction.

## Sample size and power (rule 10)

Power analysis: effect size that matters, target power at least 90%, resulting sample size.

## Pass / fail criteria

Verdict tokens and the exact rule that assigns each one, e.g.
`HOLDS` if ..., `REJECTED` if ..., `BLIND` if the positive control fails.

## Deviations

Any later change goes in a dated addendum (`PREREG_ADDENDUM_A.md`), never in this file.
