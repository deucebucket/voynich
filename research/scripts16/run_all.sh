#!/usr/bin/env bash
# Round 16 (issue #79).  CPU only, 4 worker processes.  About 70 minutes in total.
set -euo pipefail
cd "$(dirname "$0")"
python3 160_criteria.py            # pass/fail criteria (never overwritten)
python3 161_prep.py                # image -> darkness maps (results16/cache/prep)
python3 162_positive_control.py    # synthetic show-through control, BEFORE the real pairs
python3 163_pairs.py               # leaf pairs, facing pairs, decoy nulls, per-line densities
python3 164_tests.py               # mapping accuracy, prevalence, H1, H2, candidate lines
python3 165_offset_search.py       # blind rotated offset-partner search (Stolfi f66v lead)
python3 166_examples.py            # crops of the top candidate lines
python3 168_f1r.py                 # what the marks on f1r are (show-through / offset / stain / retouch proxy)
python3 169_mirror_master.py       # issue #84: shading axis, taper, margins vs mirrored controls
