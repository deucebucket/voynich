## What this PR is

- [ ] Preregistration (`rounds/c<NNN>/PREREG.md`, no Voynich evaluation numbers)
- [ ] Results of a preregistered round (`rounds/c<NNN>/`)
- [ ] Replication (`rounds/c<NNN>/` with `"replicates"` in round.json)
- [ ] Tooling / docs / data source / bug fix

Proposal issue: #

## Method-rule checklist (results PRs)

- [ ] 1. Controls run under identical processing, and their expected behaviour checked before quoting Voynich numbers
- [ ] 2. Positive control included; detection rate reported; round marked blind if it failed
- [ ] 3. Own-shuffle null reported as mean, sd, z, ratio
- [ ] 4. No saturated metric (null not at the metric's ceiling)
- [ ] 5. Same-size, same-segmentation controls
- [ ] 6. Labels/circles/radii excluded from adjacency statistics; no pair crosses a gap
- [ ] 7. Hypothesis tested as worded in the proposal issue
- [ ] 8. No decipherment, translation or meaning claims; candidates "not certified"
- [ ] 9. No published report, prereg or results file edited (research/ untouched)
- [ ] 10. Power analysis in the prereg; >= 200 seeds for the main statistic, >= 1,000 permutations for p-values; no k-of-n gates; multiple comparisons corrected; every run reported
- [ ] Prereg merged before the evaluation ran (link the prereg PR)
- [ ] Every deviation from the prereg is listed in the report
- [ ] `python3 reproduce.py --round c<NNN>` reports MATCH
- [ ] `python3 kit_tools/scan_private.py` passes
