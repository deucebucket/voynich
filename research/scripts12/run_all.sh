#!/bin/bash
# Round 12 run order (4 worker processes at most; see spacing/common.py N_WORKERS).
set -x
cd "$(dirname "$0")/.."
python3 scripts12/121_voynich.py            > results12/voynich_log.txt 2>&1
python3 scripts12/122_segmentation.py       > results12/segmentation_log.txt 2>&1
python3 scripts12/123_markers.py 5          > results12/markers_log.txt 2>&1
python3 scripts12/120_grid.py singles 30    > results12/grid_singles_log.txt 2>&1
python3 scripts12/120_grid.py combos 10     > results12/grid_combos_log.txt 2>&1
python3 scripts12/124_fit.py                > results12/fit_log.txt 2>&1
# then: python3 scripts12/120_grid.py top 30 <nearest combinations>; python3 scripts12/124_fit.py
