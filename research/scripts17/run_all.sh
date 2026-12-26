#!/usr/bin/env bash
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
# Round 17 (issue #96).  CPU only, 4 worker processes.  About 25 minutes in total.
set -euo pipefail
cd "$(dirname "$0")"
python3 170_criteria.py            # pass/fail criteria (never overwritten); see also results17/criteria_amendment_1.json
python3 171_measure.py             # line mapping, darkness cache, every mapped line measured (no hit is scored)
python3 172_positive_control.py    # synthetic overlines on real crops + mapping control, BEFORE the real test
python3 173_primary.py             # the pre-registered primary test, landing classes, sensitivity
python3 174_secondary.py           # which gallows extend, hands/sections, style vs content length model
python3 175_scope.py               # scope-marker analysis: glyph-unit spans, boundaries, recurrence, hooks
python3 176_crossing.py            # standard forms, crossings, elongation, tone
python3 177_locate_crops.py        # template-match Owner's crops to their folios
python3 179_split_gallows.py       # ZL split gallows (@132/@133) as labelled spans; detector check
python3 178_examples.py            # example crops with overlays
