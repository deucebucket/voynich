# Method rules

These are the rules every project round follows and every contributed round must follow. A pull request
that breaks one of them is not merged as evidence; it can be merged as a pilot or a note, labelled as such.

1. **Controls first.** Every number is paired with controls under identical processing: Bede and Caesar
   (Latin), Dante and the Decameron (Italian), a substitution-enciphered Latin, a Timm-style generated
   imitation, and a token-shuffled Voynich. Controls are checked to behave as expected before any Voynich
   number is quoted.
2. **Positive controls required.** A test must be shown to detect the thing it claims to exclude (a planted
   interleaving, a known cipher, a known transform). A test that cannot fail says nothing; rounds 4 and 9
   are the cautionary cases.
3. **Own-shuffle nulls, at least 30 seeds,** reported as mean, sd, z and ratio. Single-seed nulls are not
   accepted. (Rule 10 raises the default.)
4. **No saturated metrics.** If the null sits on the metric's ceiling, the metric is replaced.
5. **Same-size, same-segmentation controls.** Equal token counts; controls carry the Voynich page and line
   skeleton as well as their natural one.
6. **Label running text honestly.** Labels, circles and radii are excluded from adjacency statistics; no
   pair crosses a gap.
7. **Test the hypothesis as its proposer stated it.** The test is built from the proposer's own wording,
   not from a paraphrase (the round 2 miss). In the project's private record the wording is kept
   verbatim; in this public repository project hypotheses are referenced to the ledger's Research
   Questions sheet. Contributed proposals are quoted from the public issue that proposed them.
8. **No decipherment claims.** Candidates are "not certified" until they survive the shuffle control. No
   assigned meanings, no translations.
9. **Published reports are not edited after the fact.** Corrections go in a new round (or a sub-round such
   as `23b`) and in the ledger grade.
10. **Large pulls, no slim tests.** Make coincidence implausible by size, not by selection:
    - Sample sizes are set by a power analysis written into the prereg (target at least 90% power at the
      effect size that matters), then pulled as large as the data allow. A set of a few dozen items or
      fewer is a pilot: reported as descriptive, never certified.
    - Nulls: 30 seeds is the floor, not the target. Default to at least 200 shuffle seeds for the main
      statistic and at least 1,000 permutations for any p-value; positive and negative controls run on at
      least 30 seeds each.
    - No k-of-n gates over a handful of items ("2 of 3 controls", "best of 3 runs"). Every named control
      must pass on its own, and a round reports each one that failed. No picking the best run or seed:
      every run is reported.
    - Multiple comparisons are corrected (Holm or a stated FDR) over everything tested, including
      exploratory arms that are quoted.

## Preregistration

Write `PREREG.md` with fixed pass/fail criteria, the controls, the positive control, the null and the
sample size, and merge it before any evaluation runs. Never edit a prereg after results exist; add a dated
addendum instead. If the controls fail, the round is reported as blind or uncertified, not as a rejection.

## Ledger grades

- **Holds**: the preregistered test passed with working controls and an adequate null, within the stated scope.
- **Partial Support**: some arms hold, or the result holds only in a narrower scope, or the null is weak.
- **Not interpretable**: the controls failed, the instrument was blind, or the test could not be decided.

Null strength (STRONG, WEAK, MIXED, N/A) states the power or positive-control basis. Wording follows
`research/docs/ledger/wording_rules.tsv`: no "proves", "deciphers", "means" or similar.
