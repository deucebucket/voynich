#!/bin/bash
# Round 13 run order (one job at a time, 4 worker processes at most).
cd "$(dirname "$0")"
python3 run_66_strata.py 30 4         > ../results13/run66.log  2>&1   # #66 strata + nulls
python3 run_66b_crosstab.py           > ../results13/run66b.log 2>&1   # strata x Currier/hand/section
python3 run_67_compounds.py 30 4      > ../results13/run67.log  2>&1   # #67
python3 run_68_phrases.py 30 4        > ../results13/run68.log  2>&1   # #68
python3 run_66c_control_nulls.py 30 4 > ../results13/run66c.log 2>&1   # nulls for the #66 controls
python3 run_66d_codeswitch.py 30 4    > ../results13/run66d.log 2>&1   # #66 test 1b
python3 summarize13.py                > ../results13/summary13.md
