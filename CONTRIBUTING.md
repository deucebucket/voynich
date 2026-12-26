# Contributing

Contributions are welcome: new tests, replications of existing rounds, bug reports about an instrument,
and better data sources. Everything is judged by the method rules in
[`docs/METHOD_RULES.md`](docs/METHOD_RULES.md).

## Ground rules

- **No decipherment claims.** Do not submit translations, readings or assigned meanings as findings.
  If you believe a reading is right, propose a test that would fail if it were wrong.
- **Prereg first, results second.** A new test is merged in two pull requests: the preregistration, then
  the results. The prereg fixes the pass/fail criteria before any evaluation runs.
- **Controls, positive control, large pulls.** Every test runs the standard controls, a positive control
  that shows the test can detect what it rules out, and an own-shuffle null with at least 200 seeds for the
  main statistic (30 is the absolute floor), on as much data as available (rule 10).
- **Everything is reported.** Failed controls, failed arms, and deviations from the prereg go in the report.

## Ways to contribute

| You want to | Open | Then |
|---|---|---|
| Propose a new test | an issue with the **Test proposal** template | discuss; then a prereg PR (`rounds/c<NNN>/PREREG.md`) |
| Re-run a round and report the outcome | an issue with the **Replication report** template | attach `reproduce.py` output; a replication row is added to the ledger |
| Report a bug or an instrument problem | an issue with the **Bug / instrument problem** template | a fix PR; a published round is never edited, a fix becomes a new round or sub-round |
| Suggest or fix a data source | an issue with the **Data source** template | include the licence and a fetch script |

## Contributed rounds

Contributed rounds live in `rounds/c<NNN>/` (c001, c002, ...), separate from the project's numbered rounds
in `research/`. Copy `rounds/TEMPLATE/` and follow [`docs/HOW_TO_ADD_A_TEST.md`](docs/HOW_TO_ADD_A_TEST.md).

1. **Prereg PR** (`prereg/c<NNN>-<slug>`): `rounds/c<NNN>/PREREG.md` and, if useful, a pilot script that
   checks the controls behave as expected. No Voynich evaluation numbers in this PR.
2. **Results PR** (`round/c<NNN>-<slug>`): scripts in `rounds/c<NNN>/scripts/`, outputs in
   `rounds/c<NNN>/results/`, `rounds/c<NNN>/REPORT.md`, and a `rounds/c<NNN>/round.json` with the ledger
   fields (question, verdict token, proposed grade, null strength and basis). CI re-runs the round with
   `reproduce.py --round c<NNN>` when it is fast enough (under 10 minutes).
3. A maintainer grades the round and regenerates the ledger (`docs/MAINTAINERS.md`). The contributor is
   credited by GitHub handle in the ledger row's source (the PR link).

## Code style

Python 3.12+, standard library plus numpy (and scipy/matplotlib/OpenCV for image work). Scripts find the
repository root from their own path and write only into their own results directory. Reuse the shared
metrics (`research/scripts10/lib10.py`, `research/scripts/vstats.py`, `research/scripts4/common4.py`)
instead of reimplementing them, so numbers stay comparable across rounds. Fix seeds and record them.
Do not use Python's built-in `hash()` for anything that affects results (it is salted per process; see
`docs/REPRODUCIBILITY.md`).

## Privacy

Do not commit personal information, credentials, machine-specific paths or chat logs. CI runs
`kit_tools/scan_private.py` on every pull request and fails on any finding.

## Licence of contributions

By contributing you agree that code is released under MIT and text, results and data under CC BY 4.0
(`LICENSING.md`). Third-party data you add must have a licence that allows redistribution; record it in
`DATA_LICENSES.md`.

## Conduct

See [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
