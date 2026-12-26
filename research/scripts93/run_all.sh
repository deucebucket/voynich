#!/bin/sh
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
# Round 93 pipeline. Steps 931/933 need the by-eye locate outputs (results93/work/locate_out/) and the
# label files (results93/work/labels/), produced by agents following results93/work/LOCATE_BRIEF.md and
# LABEL_BRIEF_v2.md.  CPU only, nice 10.
set -e
cd "$(dirname "$0")"
N="nice -n 10 python3"
$N 930_paragraphs.py
$N 931_locate_sheets.py
$N 932_find_owner_crops.py
$N 933_crops.py
$N 934_composite_text.py
$N 935_catalogue.py
$N 936_tests.py
$N 937_structure.py      # writes counting.json, which 938 reads
$N 938_numbers.py
$N 938_numbers.py --finalize
$N 939_contact_sheet.py
$N 940_families.py
$N 941_tables.py
