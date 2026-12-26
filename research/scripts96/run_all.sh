#!/bin/bash
# Round 96: stroke tracer validation + book run. CPU only, at most 3 processes in total.
# Run from the repo root. Inputs not in git: library/ (page images), results22/work/voynich_manifest.json,
# data96/line_boxes_extra.json is a copy of tools/workshop_sync/data/line_boxes_extra.json (workshop branch): verified line boxes for f1r, f3r.
# results17/cache/dark/*.npz (see results22 / results17 READMEs to rebuild).
set -e
M=$(pwd)
SRC=$M/library/manuscripts/voynich/source
BG="0005-f2r 0020-f9v 0025-f13r 0041-f21r 0049-f25r 0091-f46r 0098-f49v 0135-f75r 0191-f107r"
# 1. synthetic validation (trains tools/stroketrace/fusion_model.json on train tiles; numbers on test tiles)
nice -n 10 python3 -m tools.stroketrace.validate_synth --pages $(for b in $BG; do echo $SRC/$b.jpg; done) \
    --out results96/validation/synth --per 16 --workers 1
# (synth_tiles.pkl, the tile cache, is written next to the metrics; it is large and not committed)
cp results96/validation/synth/fusion_model.json tools/stroketrace/fusion_model.json
# 2. real validation on the hand-traced snippets (data96/gt_A.json, gt_B.json)
nice -n 10 python3 -m tools.stroketrace.validate_real --gt data96/gt_A.json data96/gt_B.json --images $SRC \
    --out results96/validation/real --conditions data96/conditions.json --synth results96/validation/synth/synth_metrics.json \
    --manifest results22/work/voynich_manifest.json --deskew-dir results17/cache/dark \
    --boxes data96/line_boxes_extra.json
# 3. book run (resumable; per-page outputs are git-ignored)
nice -n 10 python3 -m tools.stroketrace.cli run --images $SRC --out results96/stroketrace \
    --manifest results22/work/voynich_manifest.json --deskew-dir results17/cache/dark \
    --boxes data96/line_boxes_extra.json --transcription results22/transcription_auto.json --workers 2
# 4. census (interline joins etc.)
H=$(python3 -c "import json;print(json.load(open('results96/stroketrace/run_summary.json'))['params_hash'])")
python3 -m tools.stroketrace.census results96/stroketrace results96/census.json --meta data/eva_lines.jsonl --hash $H
# 5. join precision check (by eye) and figures
python3 scripts96/960_figures.py results96/validation/synth results96/stroketrace results96/examples
