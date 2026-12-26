# How to add and run a test

This walks through a contributed round from idea to ledger row. Read `docs/METHOD_RULES.md` first and
check `rounds/INDEX.md` and `research/hypotheses/convergence.md`: many obvious questions are already
tested, and the constraint map says what earlier rounds rule out.

## 0. Set up

```
git clone https://github.com/deucebucket/voynich && cd voynich
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
make data                      # fetch inputs and build the corpora (data10/corpora10b.json etc.)
python3 reproduce.py --round 4     # check your setup reproduces a published round (about 3 minutes)
```

## 1. Propose (issue)

Open an issue with the **Test proposal** template: the question in your own words, the statistic, the
controls, the positive control, the expected outcome under each hypothesis, and a rough sample size.
Maintainers reply with prior rounds that touch it and a round number `c<NNN>`.

## 2. Preregister (first pull request)

```
cp -r rounds/TEMPLATE rounds/c001          # use your assigned number
git checkout -b prereg/c001-short-slug
```

Fill in `rounds/c001/PREREG.md` completely (pass/fail rule, controls, positive control, seeds, power).
You may add and run a pilot on the controls only (`scripts/01_controls.py`) to check that the controls
behave and the positive control is detectable. Do not run the Voynich evaluation yet. Open the PR; it is
merged when a maintainer confirms the prereg is complete. After the merge, the prereg is frozen.

## 3. Run (second pull request)

```
git checkout -b round/c001-short-slug
python3 rounds/c001/scripts/01_controls.py
python3 rounds/c001/scripts/02_voynich.py
python3 reproduce.py --round c001          # must report MATCH against your committed results
python3 kit_tools/scan_private.py rounds/c001
```

Commit `scripts/`, `results/` (JSON), `REPORT.md` and `round.json` (with the reproduce commands and the
ledger fields). Report every control, the positive control, every arm and every deviation. Open the PR with
the PR template's checklist filled in. CI runs the scanner, the ledger tests and, when the round is fast
enough (round.json `reproduce.timeout` at most 600 s), `reproduce.py --round c001`.

## 4. Grade and ledger

A maintainer reviews the report against the prereg, assigns the grade and null strength (the grade can be
lower than proposed), and regenerates the ledger. The contributed round appears as its own row, with the
results PR as its source and your GitHub handle as contributor.

## Replications

To report a replication of a project round, run `python3 reproduce.py --round <key> --keep`, and open a
**Replication report** issue with the verdict table, your platform, Python and numpy versions, and any DIFF
lines. Independent re-implementations (your own code for a published test) are especially valuable: put
them in `rounds/c<NNN>/` like a contributed round, with the original round named in `round.json`
(`"replicates": "R171"`). Replications get their own ledger rows (type "Replication").

## Rules of thumb

- Write only into your round's `results/`. Never modify `research/`: it is the published record.
- Reuse `research/scripts10/lib10.py` metrics and loaders so numbers are comparable.
- Fix every random seed and record it in the output JSON.
- Do not use Python's `hash()` for anything that affects results; use `hashlib` or explicit seeds.
