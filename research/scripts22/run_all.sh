#!/bin/sh
# Round 22: glyph clusters, font and automatic transcription.  CPU only, at most 4 workers.
# Needs results17/measure.json and results17/cache/dark/ (round 17) and data10/corpora10b.json.
set -e
cd "$(dirname "$0")/.."
python3 -W ignore scripts22/221_control_print.py      # positive control (printed pages, OCR reference)
python3 -W ignore scripts22/222_voynich_run.py        # segment, cluster, font, transcription (about 5 min)
python3 -W ignore scripts22/223_voynich_agreement.py  # agreement with corpus 10b + 30-seed null (about 10 min)
python3 -W ignore scripts22/224_rohonc_demo.py        # demo without a reference
python3 -W ignore scripts22/225_font_check.py         # font loads and renders
