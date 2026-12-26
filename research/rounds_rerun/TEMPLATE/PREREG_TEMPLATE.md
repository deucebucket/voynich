# PREREG<N>R: <title> (rule-10 rerun of round <N>)

Copy this file to `scripts<N>r/PREREG<N>R_<TOPIC>.md`, fill every field, and merge it on a `prereg/<N>r-<slug>`
branch before any evaluation runs (AGENTS.md). Never edit it after results exist; use an addendum.
The script skeleton is `rounds_rerun/TEMPLATE/rerun_skeleton.py`; results go to `results<N>r/` through
`lib_r10.results.write` (round key `<N>r` in tools/ledger).

## 1. What is rerun and why

- Original round, report and results file: `scripts<N>/REPORT<N>_*.md`, `results<N>/<file>.json`.
- Scope-review row (`var/reviews/rounds/ALL_ROUNDS_SCOPE_REVIEW.tsv`, round <N>): quote `rerun_what` and `reason`.
- The statistic, defined by the function it reuses (import it, do not reimplement): `<module.function>`.
- If the hypothesis is the owner's, his words verbatim (method rule 7).

## 2. Rule-10 checklist (every box is a fixed commitment; an unticked box is a stated deviation)

Data and scope
- [ ] Transcriptions: `zl it rf gc cd fg` (list any left out and why; `lib_r10.transcriptions.coverage_report()` numbers quoted)
- [ ] Carvings: `glyph` plus at least two of `glyph10 s1 s2 s3 stolfi`, plus `raw`; spaces `split` and `merge`
- [ ] Strata: all, per hand, per Currier language, per section (`lib_r10.strata`); minimum stratum size: <min_tokens>
- [ ] View: `running` (labels excluded from adjacency, method rule 6) or justify another
- [ ] Sample size from a power analysis at the effect that matters (>= 90% power): pilot z / n or effect and sd,
      `lib_r10.power.n_for_power_*` output quoted. Sets of a few dozen items or fewer are pilots only.

Controls (method rules 1 and 5), each built by `lib_r10.controls.load_set` in the same call
- [ ] Bede, Caesar, Dante, Decameron on the matched skeleton (equal token count)
- [ ] substitution-encrypted Latin (seed 1), Timm-style generated fake (seed 8), within-page shuffled Voynich (seed 20261117)
- [ ] Expected behaviour of each control written down here, before running: <table>

Nulls (method rule 3 and 10)
- [ ] Null kind(s): <within_page | within_line | within_paragraph | label_permutation>, and what each removes
- [ ] >= 200 shuffle seeds for every statistic; >= 1,000 draws wherever a p-value is quoted; every draw saved
      (`null_values`)
- [ ] Not saturated: the null is not on the metric's ceiling (`saturated` flag false), method rule 4

Positive and negative controls (method rule 2)
- [ ] Planted effect: <what is planted, into which text>, effect sizes <e1 e2 e3 e4>, >= 30 seeds each
      (`lib_r10.power.power_curve`); detection rule: <rule>
- [ ] False-positive rate from effect 0 and from each negative control on the same seeds; maximum: <0.10>

Decision rules
- [ ] Every gate named here, each evaluated on its own (`lib_r10.gates.GateSet`; no k-of-n, no best run):
      | gate | statistic / control | threshold | runs it applies to |
- [ ] Multiple comparisons: Holm over every Voynich cell of the grid (all transcriptions x carvings x spaces x
      strata x statistics), including exploratory arms that will be quoted
- [ ] Outcome wording fixed in advance for: all gates pass / any control gate fails (blind, not a rejection) /
      Voynich gate fails

## 3. Runtime and scheduling

- Estimated from the CI-scale run (`--scale ci`, see the skeleton): <minutes> at full scale on <cores>.

## 4. Deviations

None at registration. Any later change goes in `PREREG<N>R_ADDENDUM_A.md`.
