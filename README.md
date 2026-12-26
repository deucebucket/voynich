# Voynich manuscript: statistical tests against controls (reproduction kit)

This repository holds the scripts, preregistrations, reports and machine-readable results of a single
research project that runs statistical tests on the text and drawings of the Voynich manuscript
(Beinecke Rare Book and Manuscript Library, MS 408). It exists so that the tests behind the public
evidence ledger can be re-run and the published numbers checked, as far as the shipped and fetchable inputs
allow (see "What reproduces" below).

**What it is not.** No decipherment, translation, language identification or meaning is claimed
anywhere in this repository. Results are numbers measured against controls. The work comes from one
project and has not been independently replicated; parts of it were re-checked internally and several
early conclusions did not survive that audit (see the trust ratings in
[`docs/PROJECT_STATUS.md`](docs/PROJECT_STATUS.md) and the grades in the ledger).

**What reproduces.** In a partial full run from a clean clone (all 185 rounds, details in
[`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md)), 48 rounds reproduced their committed results (MATCH),
94 need inputs the kit cannot ship (mostly full-resolution page images), 17 did not finish within the time
limit on a loaded machine, 8 differ for documented reasons, 16 are skipped by design, and 2 others failed
or had nothing to compare. Expect a random round to need inputs or hours of compute; rounds 4 and 171 are
good first checks. The research tree was re-exported after that run (source state of 2026-11-29) and gained
round 169, round 170, the font QA rounds and the rule-10 reruns under `research/rounds_rerun/` (14r, 19r, 49r, 51r,
70r, 75r, 121r, 125r, 134r, AAr); those have not yet been re-run from a clean clone and are not in the counts above.

- Repository: <https://github.com/deucebucket/voynich> is the URL this repository will have when it is
  released; links in the kit use it.
- Issue and pull-request numbers written as `#N` or "source issue #N" in the research files refer to the
  project's private tracker, not to this repository's issues; the tracker itself is not public.
- Public evidence ledger (Google Sheet, read-only): <https://docs.google.com/spreadsheets/d/1ACHZz8mBUOxB9PRWtcV8unBqEdjCCLMNyAqzX3vn7TE/edit>
- Round index (ledger row IDs to files in this repository): [`rounds/INDEX.md`](rounds/INDEX.md)
- Method rules: [`docs/METHOD_RULES.md`](docs/METHOD_RULES.md)
- How to contribute a test: [`CONTRIBUTING.md`](CONTRIBUTING.md), [`docs/HOW_TO_ADD_A_TEST.md`](docs/HOW_TO_ADD_A_TEST.md)

## Viewing the manuscript (Manuscript Workshop)

To look at the pages next to the transcriptions and findings, use the separate, local
[Manuscript Workshop](https://github.com/deucebucket/manuscript-workshop): import Yale's IIIF manifest of
MS 408, the kit's IVTFF transliterations and its ledger findings. Step-by-step guide: [`docs/WORKSHOP.md`](docs/WORKSHOP.md).

## How the work was done

- **Questions and hands-on work.** The project owner set the research questions, did hands-on testing,
  inspected the manuscript images, and made the human labels and judgements the image rounds rely on
  (for example the blinded two-pass gallows crop labels of round 160c). Those labels are published as
  data in [`data/human_labels/`](data/human_labels/README.md).
- **Analysis.** AI agents wrote and ran most of the analysis scripts and drafted most reports, under the
  owner's direction. Each round's code, outputs and report are kept together and are not edited after
  publication; corrections are made in later rounds.
- **Preregistration.** From round 11 on, most rounds fix their pass/fail criteria in a preregistration
  (`PREREG*.md`) meant to be committed before the evaluation ran. Deviations are disclosed in the report or in
  a dated addendum. **This repository's history is fresh (it starts at the export), so the order cannot be
  checked here.** [`docs/PREREG_TIMELINE.md`](docs/PREREG_TIMELINE.md) lists, per round, when the
  preregistration and the first results were committed in the project's private history. Of 148 rounds with a
  `PREREG*.md` file, 97 have the preregistration committed before any results; 49 have both in the same commit,
  so git does not record their order; 2 have no committed results. The timeline is the project's own record
  and cannot be verified independently from this repository.
- **Controls.** From round 10 on, every Voynich number is meant to be paired with the same statistic on control texts (Latin, Italian,
  substitution-enciphered Latin, a generated imitation, and a shuffled Voynich), a shuffle null with many
  seeds, and a positive control showing the test can detect what it claims to rule out (the audit of rounds
  1 to 9 found that early rounds did not always meet this; see `docs/PROJECT_STATUS.md`).
- **Adversarial review.** Rounds 1 to 9 were re-checked by independent audit scripts (`research/audit/`),
  and later batches were reviewed by separate agents and models (`research/review/`). The ledger grades
  every round (Holds, Partial Support, Not interpretable) and states how strong its null is.

## Repository layout

| Path | Contents |
|---|---|
| `research/` | The research tree, exported from the project's working repository with the same relative paths: `scriptsN/` (code, and from round 11 the `PREREGN_*.md` and `REPORTN_*.md`), `resultsN/` (outputs, the evidence), `dataN/` (derived inputs), `REPORT*.md` for rounds 1-10 and 172, `audit/`, `review/`, `hypotheses/` (registry and constraint map), `ledger/` (prior-research claims), `docs/ledger/` (grades and research questions behind the ledger), `tools/` (image and tracing helpers). |
| `research/scripts/vstats.py`, `research/scripts4/common4.py`, `research/scripts10/lib10.py` | Shared metric libraries; later rounds import them. Use `lib10.py` with corpus version `10b` for new work. |
| `rounds/` | `INDEX.md` and one card per round (`rounds/R<key>/README.md`) listing its ledger rows, prereg, report, scripts, results and data; `rounds/TEMPLATE/` for new contributed rounds; contributed rounds as `rounds/c<NNN>/`. |
| `fonts/` | The project's traced Voynich fonts (OFL 1.1): what each is, how it was traced, specimen, and how to use them; the font files stay at their research paths. |
| `data/human_labels/` | The owner's human labels as CSV, with a README per set (procedure, counts, agreement). |
| `ledger_tool/` | Builds the evidence ledger spreadsheet from this repository (project rounds, contributed rounds, replications). |
| `kit_tools/` | Private-information scanner, export/sync from the working repository, alignment manifest and check, input manifest and fetcher, index builder. |
| `reproduce.py`, `Makefile`, `requirements.txt` | Reproduction harness (see the coverage note at the top). |
| `LICENSE`, `LICENSE-DATA`, `LICENSING.md`, `DATA_LICENSES.md` | MIT for code, CC BY 4.0 for the project's text and data, and every third-party source with its licence and whether it is included or fetched. |

Paths cited in the ledger's Provenance sheet (for example `scripts171/REPORT171_CURRIER_A_STEP.md`) are
found here under `research/` (for example `research/scripts171/REPORT171_CURRIER_A_STEP.md`).
`kit_tools/public_paths.tsv` maps every cited path to its location here, or says why it is not included.

## Reproduce

Requirements: Python 3.12 or later with numpy (pinned in `requirements.txt`); image rounds also need
scipy, matplotlib, OpenCV and Pillow. About 1.5 GB of free disk for the derived corpora.

```
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

make data          # fetch the inputs the kit cannot ship (licence) and build the corpora
make verify        # re-run the smoke set of rounds and compare with the committed results
python3 reproduce.py --round 4          # one round (about 3 minutes)
python3 reproduce.py --all              # every round (hours; see notes below)
python3 reproduce.py --list             # rounds, scripts and known issues
```

`reproduce.py` runs a round's scripts in a shadow copy of `research/` whose results directories start
empty, then compares every JSON value with the committed results (numbers within a relative tolerance,
default 1e-6) and prints MATCH, DIFF, ERROR, NO-OUTPUT, NO-REFERENCE (committed results withheld) or SKIPPED per round. A DIFF or ERROR is reported,
never hidden. Rounds with known reproduction problems are listed in `kit_tools/rounds.json` and in
[`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md), which also holds the latest smoke-run table.

**Coverage.** Not every ledger row can be re-run from this kit. Results files that embedded the owner's name
or a local path are shipped as redacted copies whose numbers are verified identical to the originals; files
that quote the owner or hold his free-text notes, and a few licence-restricted inputs, are withheld (counts by
category in `kit_tools/excluded_summary.tsv`). Several rounds need inputs the kit cannot ship (full page
images, the private workshop library, some third-party corpora); `reproduce.py` reports these as SKIPPED or
NEEDS-INPUT and names the missing input. `docs/REPRODUCIBILITY.md` gives the latest clean-clone results.

Some inputs are not in the repository because their licence is unclear or they are large; they are
listed with the sha256 of the copy the published results were computed from in `kit_tools/inputs.tsv`,
and `python3 kit_tools/inputs.py status` shows which are present and verified. Image rounds read crops
that are included; rounds that need full-resolution page images are not run by `make data` and report
NEEDS-INPUT (the images are available from Yale's IIIF service; see `docs/WORKSHOP.md` for the manifest).

## Manuscript workshop (separate repository)

See [Viewing the manuscript](#viewing-the-manuscript-manuscript-workshop) above and [`docs/WORKSHOP.md`](docs/WORKSHOP.md).

## Status of the evidence

The ledger is the authoritative summary: one row per report, preregistration and addendum, each graded
with its null strength and the reason. A short, evidence-scoped description of the strongest
distributional results is in the ledger's Start Here sheet. None of them is a reading or a meaning.

## Privacy and alignment

This kit is a filtered export of a private working repository. Agent session notes, the owner's personal
notes and messages, local machine configuration and credentials are excluded. Where a report or
preregistration quoted the owner, the quotation is replaced by
"[project hypothesis, see Research Questions in the ledger]" and a note at the top of the file says so.
`kit_tools/alignment.tsv` lists every shipped file with its source path, both sha256 hashes and its status
(IDENTICAL, REDACTED, ADAPTED, KIT-ONLY); files that are not shipped are only counted by category
(`kit_tools/excluded_summary.tsv`). Results and data files are byte-identical, or metadata-stripped images
with identical pixels, or redacted copies in which only string values changed and every number is identical
(`kit_tools/check_numbers.py`, `kit_tools/check_images.py`).
`python3 kit_tools/check_alignment.py` verifies the manifest and `python3 kit_tools/scan_private.py` scans
every file. Both run in CI.

## Licence

Code (scripts, tools, the ledger generator, the kit tools) is MIT
([`LICENSE`](LICENSE)); the project's own research text, results, labels and data are CC BY 4.0
([`LICENSE-DATA`](LICENSE-DATA)). Third-party data keep their own licences
([`DATA_LICENSES.md`](DATA_LICENSES.md)). [`LICENSING.md`](LICENSING.md) says which applies to what. The
Beinecke MS 408 crops are bundled under Yale's open-access policy
(<https://guides.library.yale.edu/openaccess>) and credited "Beinecke Rare Book and Manuscript Library,
Yale University, MS 408"; each directory that holds them has a `BEINECKE_ATTRIBUTION.md` note.

## Citation

Please cite the repository URL (https://github.com/deucebucket/voynich), the round and the commit you used,
and state whether you re-ran the round (`reproduce.py` verdict) or quoted the committed numbers.
