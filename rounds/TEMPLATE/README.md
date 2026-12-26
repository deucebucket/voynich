# Contributed round template

Copy this directory to `rounds/c<NNN>/` (next free number) and follow `docs/HOW_TO_ADD_A_TEST.md`.

- `PREREG.md`: fill in and merge first (prereg PR).
- `scripts/`: numbered steps; `kit_paths.py` finds the research tree; write only into `results/`.
- `results/`: committed outputs (JSON), the evidence behind the report.
- `REPORT.md`: written after the results exist.
- `round.json`: ledger fields and the reproduce commands used by `reproduce.py` and `ledger_tool`.
