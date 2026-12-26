# ledger_tool

Builds the evidence ledger spreadsheet from this repository alone: the project rounds in `research/`,
plus contributed rounds and independent replications in `rounds/c<NNN>/`.

## What it builds

`python3 -m ledger_tool build` writes two files into `ledger_tool/out/` (ignored by git):

- `VOYNICH_EVIDENCE_LEDGER.xlsx`, the workbook;
- `VOYNICH_EVIDENCE_LEDGER.md`, a markdown rendering of the same cells for reviewing changes as text.

Sheets: Start Here, Evidence Ledger, Reports & Summaries, Numbers, Controls, Hypotheses, Research
Questions, Provenance. Numbers carries live formulas (z, ratio, pass or fail, check against the z the report
states); the values behind them come from the results JSON files.

The generated workbook contains generated rows only. The hand-curated rows, summary sheets and notes of the
live Google Sheet are not part of the kit (the live sheet's export holds material that cannot be public), so
they are not in this file; the Start Here sheet says so. A maintainer who holds such an export can pass it
with `--base` (see below).

## Commands

Run everything from the kit root.

```
pip install openpyxl==3.1.5 PyYAML==6.0.3          # in a virtual environment you manage; the tool never creates one
python3 -m ledger_tool build                         # writes ledger_tool/out/VOYNICH_EVIDENCE_LEDGER.xlsx and .md
python3 -m ledger_tool build --out PATH.xlsx         # another output path (the .md goes next to it)
python3 -m ledger_tool build --no-md                 # workbook only
python3 -m ledger_tool build --base EXPORT.xlsx      # maintainers: carry over curated rows and extra sheets
python3 -m unittest discover -s ledger_tool -t . -p 'test_*.py'
```

A build takes about 40 seconds (it reads every results JSON to match the z values the reports state).
Exit code 0 means the workbook was written and every cell passed the privacy check; 2 means the build failed
and nothing was written.

## Inputs

| Input | Used for |
|---|---|
| `research/REPORT*.md`, `research/scripts*/{REPORT,PREREG,ADDENDUM}*.md`, `research/docs/wave*/` | one Reports & Summaries row per document, titles and summaries, positive-control sentences, z values |
| `research/docs/ledger/grades.tsv` | grade (Holds, Partial Support, Not interpretable), null strength (STRONG, WEAK, MIXED, N/A), basis, rationale, scope: one Evidence Ledger row per record |
| `research/docs/ledger/wording_rules.tsv` | evidence-scoped wording ("proves" becomes "supports") applied to every text cell |
| `research/docs/ledger/research_questions.tsv` | Research Questions sheet, with the live grade of the rounds that tested each question |
| `research/results*/`, `research/scripts*/` | Numbers (records with observed value, null mean, null sd), Controls (which standard controls appear in the results keys), rerun commands |
| `research/hypotheses/` | Hypotheses sheet (registry and gate status) |
| `rounds/c*/round.json`, `REPORT.md`, `PREREG.md`, `scripts/`, `results/` | contributed rounds and replications |

A report round with no `grades.tsv` record still gets a row, marked "Not graded (auto-added)" with an audit
note. `grades.tsv` rows whose round has no report in the kit keep their grade and rationale, with an audit
note. No issue tracker, README status table or Google Sheet is read.

## Contributed rounds and replications

Each `rounds/c<NNN>/round.json` (schema: `rounds/TEMPLATE/round.json`) becomes one Evidence Ledger row:

| Column | Value |
|---|---|
| Round / Test ID, Round Key | the round key, for example `c001` |
| Type | `Contributed round`, or `Replication` when `"kind": "replication"` or `"replicates"` is set |
| Question | `question` |
| Audit Grade | `grade` when a maintainer set it, otherwise `Ungraded (proposed: <proposed_grade>)` |
| Headline Numbers | `verdict` if present, else `verdict_token` followed by the first paragraph of the report |
| Null Strength, basis, scope | `null_strength`, `null_basis`, `scope` |
| Graded By | `maintainer <graded_by>` when graded, otherwise "not graded (contributor proposal only)" |
| Source (report link, or results PR) | `results_pr` |
| Contributors (GitHub) | the handles in `contributors` |
| Source Path, Report link (pinned) | `rounds/c<NNN>/REPORT.md` and its link in the public repository |
| Replicates | `replicates`; the replicated project row also lists the replication in its Independent Replication column |

The round's report and preregistration also get Reports & Summaries and Provenance rows, and its results
JSON files feed Numbers and Controls. A `round.json` with a missing required field, a grade outside the three
allowed values or a null strength outside the four allowed values stops the build with a message naming the file.

## Links and provenance

All paths are relative to the kit root (`research/...`, `rounds/...`). All links point at the public
repository `https://github.com/deucebucket/voynich`, in the form `.../blob/<ref>/research/<path>` or
`.../blob/<ref>/rounds/<path>`, where `<ref>` is the full SHA from `git rev-parse HEAD` run in the kit, or
`main` when the kit is not a git checkout. Contributed rows also carry the results pull request of the
same repository. No Drive links and no links to any other repository are written, and no issue links.

## Privacy check

Every cell of every sheet, and the markdown rendering, is scanned with `kit_tools/scan_private.py` before
anything is written: the hard rules (names, host names, e-mail, home paths, tokens, private links) on all
cells, and the prose rules on free-text cells. If any cell fails, the build stops and lists sheet, cell and
rule, for example `Evidence Ledger!C14: rule home-path: ...`. Fix the source (the contributed round's
`round.json` or report, or the research file the cell came from) and build again.

Two details:

- The scanner's private-link rule matches every link into a repository with this name, because the private
  working repository has the same name. The ledger's own links go to the public repository, so exactly these
  shapes are accepted: `blob` or `tree` links pinned to a commit or `main` below `research/` or `rounds/`, and
  `pull/<n>` links. Issue, wiki and every other link shape still fail.
- Excerpts of files below `research/` are checked with the hard rules only. Those files are scanned line by
  line with all rules by `make scan`; an excerpt joins several source lines into one cell, which makes
  the prose rules fire on inline-code transliteration words and on the word "quoted". Contributed rows and every cell the tool
  writes itself get the full check.

The files in `ledger_tool/out/` are generated and ignored by git. Run `kit_tools/scan_private.py` on the
package source (the `.py`, `.md` and `.gitignore` files), not on `out/`: the workbook and its rendering hold
report excerpts that trip the prose rules when read as raw XML or as one long line.

## Uploading to the live sheet (maintainers only, manual)

Nothing uploads automatically and the tool must never run in CI (`upload` refuses when `CI` or
`GITHUB_ACTIONS` is set). Review the built workbook first, in particular the new contributed rows. You need
[rclone](https://rclone.org/) with a Google Drive remote that you configured yourself; the tool contains no
credentials, no remote name and no default sheet.

```
python3 -m ledger_tool upload --xlsx ledger_tool/out/VOYNICH_EVIDENCE_LEDGER.xlsx \
    --sheet-id <file ID of the existing sheet> --remote <your rclone remote> \
    --dest "<folder>/<name of the existing sheet>" --yes
```

It re-runs the privacy check on the file, confirms that `<remote>:<dest>` resolves to exactly the file ID
you passed, replaces the contents in place (same file ID, so the public link and sharing stay), and confirms
the ID again. Without `--yes`, without `--remote`, in CI, or when the destination does not resolve to the
given ID, nothing is uploaded. The public sheet is
<https://docs.google.com/spreadsheets/d/1ACHZz8mBUOxB9PRWtcV8unBqEdjCCLMNyAqzX3vn7TE/edit>; its file ID is the
part after `/d/`. It is shown here as the documented example only and is not embedded in the code.

## Files

`build.py` (sheets), `collect.py` (reads the kit), `discover.py` (round documents), `contrib.py`
(round.json), `grades.py`, `wording.py`, `numbers.py`, `controls.py`, `mdtext.py`, `mdexport.py`,
`privacy.py` (wrapper around the kit scanner), `upload.py`, `cli.py`, `paths.py`, `test_ledger.py`.
