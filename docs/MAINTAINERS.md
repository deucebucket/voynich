# Maintainer guide

## Updating the kit after a new round in the working repository

The research tree under `research/` is never edited by hand except to record a redaction. It is exported
from the project's private working repository at one commit:

```
# 1. Export (working mode): text files that fail the private-information scan are written with status
#    PENDING-REVIEW so they can be redacted; results/data files that fail are held back (excluded).
python3 kit_tools/sync_from_private.py export --source <path to working checkout> --commit origin/main --stage

# 2. Mechanical scrub of the pending files (links, local paths, handle, withheld name)
python3 kit_tools/scrub.py --pending

# 3. Read every pending file. Replace quotations of the project owner with
#    "[project hypothesis, see Research Questions in the ledger]" and add the redaction note at the top
#    (see an existing REDACTED report for the wording). The scanner fails closed. Accept a reviewed false
#    positive of a heuristic rule (prose, entropy) with a row in kit_tools/scan_allowlist.tsv (path, rule,
#    line_sha16 from --json output, note). A hard-rule match (e-mail, path, host, IP, token, link, handle,
#    name) can only be accepted as an exact string in kit_tools/scan_allowed_strings.tsv (rule, exact|url,
#    string, path scope, reason); never use it for a real address or path, remove those instead.
python3 kit_tools/scan_private.py research --json /tmp/scan.json

# 4. Record each changed file (the kit file itself is the redacted content; no source text is stored)
python3 kit_tools/sync_from_private.py record --source <checkout> --path research/<file> --status REDACTED --reason "owner quotations replaced; name removed"
python3 kit_tools/sync_from_private.py record --source <checkout> --path research/<file> --status ADAPTED  --reason "absolute local path replaced by repo-relative path"

# 5. Final export (strict): anything still failing the scan is excluded and listed
python3 kit_tools/sync_from_private.py export --source <checkout> --commit origin/main

# 6. Index, attribution notes, inputs manifest, checks
python3 kit_tools/build_index.py
python3 kit_tools/build_attribution.py                     # BEINECKE_ATTRIBUTION.md next to MS 408 images
python3 kit_tools/inputs.py record --source <checkout>      # only if new non-git inputs were added
python3 kit_tools/sync_from_private.py manifest
python3 kit_tools/check_alignment.py --source <checkout>
python3 kit_tools/scan_private.py --summary
python3 reproduce.py --round <new round>
```

Later exports re-apply recorded redactions automatically. When a redacted source file changed, the
redaction is carried over (using the old source from the working repository's history) and flagged
"re-review"; if it no longer applies, the file is held back until it is reviewed again.

The sync tool takes the source checkout path as an argument and embeds no private paths or credentials.
Its outputs: `research/`, `kit_tools/research_export.tsv` (one row per source file), `kit_tools/alignment.tsv`
(every file in the kit), `kit_tools/public_paths.tsv` (ledger-cited paths -> public paths),
`kit_tools/source_commit.txt`.

## Private terms for the scanner (maintainers only)

The scanner, the scrubber and the exporter never store names, handles, host names or the names of private
directories, worktrees, repositories, branches or sessions in any form (no hashes, lengths or labels; the
tests use invented placeholders). A maintainer supplies them at run time, in this order of precedence:

1. The environment variable `KIT_PRIVATE_TERMS` (entries separated by commas or new lines; if it is set, even
   empty, nothing else is read);
2. The file named by `KIT_PRIVATE_TERMS_FILE`;
3. `voynich-export/private-terms.txt` in the user's configuration directory (`$XDG_CONFIG_HOME`, by default
   `.config` in the home directory);
4. The git-ignored file `kit_tools/private_terms.local`.

One entry per line: `term` (substring, any case), `word:term` (whole word), `layout:text` (a private layout
name, rule `private-layout`; `layout:word:text` for a whole word), each optionally followed by
`=> replacement` for `kit_tools/scrub.py`. Without terms the scanner still runs every generic rule and prints
that the private-term and private-layout rules are inactive, which is how a contributor sees it.

Exclusion rules whose globs would name private directories are kept in `export_rules.private.json` next to the
terms file (or the file named by `KIT_PRIVATE_EXPORT_RULES`); `sync_from_private.py` refuses to export without
it. Back both files up privately; they are not in any repository.

CI does not receive the private terms (fork pull requests would not get a secret, and a secret can be printed
by anyone who can push a workflow). Instead a maintainer runs `python3 kit_tools/scan_private.py --summary`
with the terms supplied on every pull request before merging. `python3 -m unittest kit_tools/test_scan_private.py`
includes a test that no file contains a hash or encoding (hex, base64, base32, rot13, reversed, UTF-16, char
codes) of a private term or layout name; it runs only when the terms are supplied.

## Checks before every push

```
python3 kit_tools/scan_private.py --summary          # every file, generic rules + private terms
python3 kit_tools/check_alignment.py --source <checkout>
python3 kit_tools/check_numbers.py --source <checkout>   # REDACTED results/data: every number identical
python3 kit_tools/check_images.py --source <checkout>    # no image metadata; stripped images pixel-identical
python3 kit_tools/owner_echo_check.py --source <checkout> --issues <owner>/<private repo>   # 6-word shingles
python3 -m unittest kit_tools/test_scan_private.py
```

Export details: images are always written without metadata (`kit_tools/image_meta.py`; status ADAPTED,
pixels verified identical). Results and data files that fail the scan only on a private term, a local path,
the handle or a private link are shipped as REDACTED copies when only string values change and every number is
identical; otherwise they are withheld. Withheld files are counted by category in
`kit_tools/excluded_summary.tsv`; their names and hashes are not published.

## Publishing a rewritten history

If anything private ever reaches a commit, do not just delete it in a new commit: rebuild the tree and publish
a new root commit (`git init`, one commit with the kit identity and a UTC date), force-push it, delete every
other branch and tag on the remote, and check that the old commit SHAs can no longer be fetched
(`git fetch origin <sha>` must fail). If GitHub still serves them, delete and recreate the repository.

## Licence rules

Path exclusions with reasons are in `kit_tools/export_rules.json` (`exclude`), per-item rules driven by a
manifest (for example crops whose licence field is unverified) in `manifest_rules`. Update
`DATA_LICENSES.md` together with the rules.

## Regenerating the evidence ledger

```
pip install openpyxl==3.1.5 PyYAML==6.0.3
python3 -m ledger_tool build                 # writes ledger_tool/out/VOYNICH_EVIDENCE_LEDGER.xlsx and .md
python3 -m unittest discover -s ledger_tool -t . -p 'test_*.py'
```

It reads the project rounds from `research/` (grades in `research/docs/ledger/grades.tsv`), contributed
rounds and replications from `rounds/c*/round.json`, and applies the same grading, wording and privacy
rules as the project's ledger. Contributed rows carry the results PR as their source and the
contributors' GitHub handles.

Uploading to the live sheet is a separate, manual maintainer step and needs the maintainer's own Google
credentials; the kit contains none. Do not upload from CI. Before uploading, open the built workbook and
check the new rows; then replace the sheet contents (same file ID, so the public link stays the same):

```
python3 -m ledger_tool upload --xlsx ledger_tool/out/VOYNICH_EVIDENCE_LEDGER.xlsx --sheet-id <file id>   # requires rclone or a Drive API token configured by the maintainer
```

## Grading a contributed round

1. Check the prereg PR was merged before the results PR's first evaluation commit.
2. Re-run `python3 reproduce.py --round c<NNN>`; it must report MATCH.
3. Compare the report with the prereg: every control, the positive control, deviations.
4. Set the grade and null strength in the round's `round.json` (`grade`, `null_strength`, `graded_by`),
   then rebuild the ledger.

## Generated documents

- `docs/PREREG_TIMELINE.md`: `python3 kit_tools/prereg_timeline.py --source <private checkout>` (reads the
  private git history read-only; writes dates only, no commit ids or branch names).
- `docs/REPRODUCIBILITY.md` full-run table and `kit_tools/repro_status.tsv`: run `python3 reproduce.py --all
  --report <file>` in a clean clone after `make data` (or several `--round` shards with their own `--report`
  files), then `python3 kit_tools/repro_table.py --date <date> <report files>`; paste the table and rebuild the
  round cards with `python3 kit_tools/build_index.py`.
- `rounds/`: `python3 kit_tools/build_index.py`.

## Release checklist (before the repository is made public)

These steps are repository settings or actions outside the files, so they cannot be checked from a clone.

1. The old candidate repositories that ever held a leaked commit are deleted, not renamed or reused. Publish
   only by renaming the reviewed candidate to the release name, or by pushing to a newly created repository.
2. The release name `github.com/deucebucket/voynich` belongs to this repository (rename), so that the URLs
   in the kit (`kit_tools/public_paths.tsv`, round cards) resolve and no rename redirect points elsewhere.
3. Fetch test: every commit SHA of any earlier candidate history returns "not our ref" / 404 from the
   release repository.
4. Repository description is neutral (for example "Statistical tests of the Voynich manuscript against
   controls: scripts, preregistrations, reports and results"); wiki and projects are off.
5. Private vulnerability reporting is enabled (Settings, Code security); `SECURITY.md` and
   `CODE_OF_CONDUCT.md` point to it. It cannot be enabled while the repository is private on this plan.
6. Branch protection on `main`: pull requests required, the CI jobs required, no force pushes.
7. The issue labels used by the templates exist: `bug`, `data`, `replication`, `test-proposal`.
8. The four CI jobs have run green at least once on the release commit.
9. The manuscript-workshop repository is public (the README and `docs/WORKSHOP.md` link to it), and its
   release tag is written into `docs/WORKSHOP.md`.
10. The public ledger sheet, opened from a second, unrelated Google account, shows no personal display
    name of the owning account.
11. A maintainer runs `python3 kit_tools/scan_private.py --summary` with the private terms supplied and
    the other checks in "Checks before every push" on the release commit.
