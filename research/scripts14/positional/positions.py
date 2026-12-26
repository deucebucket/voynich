"""Position classes at line scale and paragraph scale.

Line scale (lines of >= 5 words, first token `li`, last token `lf`, no `brk` inside):
    L_first, L_second, L_middle, L_penult, L_last
    L_first_nonpi   line-first words that are not paragraph-first
Paragraph scale, word order (paragraphs of >= 5 words whose first token is `pi`):
    P_first, P_second, P_middle, P_penult, P_last
    PL1_rest        the rest of the paragraph's first line (first word excluded)
Paragraph scale, line order (paragraphs of >= 5 lines; INTERIOR words only, so that
line-edge effects are kept out):
    PLi_first, PLi_second, PLi_middle, PLi_penult, PLi_last
A position that needs an adjacency to the edge (second, penultimate) is skipped when
a `brk` flag sits on that adjacency.
"""
from collections import defaultdict

import numpy as np

from .common import L, par_ids

LINE_POS = ["L_first", "L_first_nonpi", "L_second", "L_middle", "L_penult", "L_last"]
PAR_POS = ["P_first", "PL1_rest", "P_second", "P_middle", "P_penult", "P_last"]
PARLINE_POS = ["PLi_first", "PLi_second", "PLi_middle", "PLi_penult", "PLi_last"]
ALL_POS = LINE_POS + PAR_POS + PARLINE_POS
MIN_WORDS = 5
MIN_LINES = 5


def position_classes(tokens):
    """{position name: sorted np.array of token indices}."""
    out = {k: [] for k in ALL_POS}
    lines = L.groups(tokens, "ln")
    for idxs in lines:
        n = len(idxs)
        if n < MIN_WORDS or not tokens[idxs[0]]["li"] or not tokens[idxs[-1]]["lf"]:
            continue
        if any(tokens[i]["brk"] for i in idxs[1:]):
            continue
        out["L_first"].append(idxs[0])
        if not tokens[idxs[0]]["pi"]:
            out["L_first_nonpi"].append(idxs[0])
        out["L_second"].append(idxs[1])
        out["L_middle"].extend(idxs[2:-2])
        out["L_penult"].append(idxs[-2])
        out["L_last"].append(idxs[-1])

    pid = par_ids(tokens)
    pars = defaultdict(list)
    for i, p in enumerate(pid):
        if p is not None:
            pars[(tokens[i]["pg"], p)].append(i)
    line_of = {}
    for k, idxs in enumerate(lines):
        for i in idxs:
            line_of[i] = k
    for idxs in pars.values():
        if not tokens[idxs[0]]["pi"]:
            continue
        plines = defaultdict(list)
        for i in idxs:
            plines[line_of[i]].append(i)
        plines = [plines[k] for k in sorted(plines)]
        if len(idxs) >= MIN_WORDS:
            out["P_first"].append(idxs[0])
            if not tokens[idxs[1]]["brk"]:
                out["P_second"].append(idxs[1])
            out["P_middle"].extend(idxs[2:-2])
            if not tokens[idxs[-1]]["brk"]:
                out["P_penult"].append(idxs[-2])
            out["P_last"].append(idxs[-1])
            if len(plines) >= 2:
                out["PL1_rest"].extend(plines[0][1:])
        if len(plines) >= MIN_LINES:
            def interior(line):
                return [i for i in line if not tokens[i]["li"] and not tokens[i]["lf"]]
            out["PLi_first"].extend(interior(plines[0]))
            out["PLi_second"].extend(interior(plines[1]))
            for ln in plines[2:-2]:
                out["PLi_middle"].extend(interior(ln))
            out["PLi_penult"].extend(interior(plines[-2]))
            out["PLi_last"].extend(interior(plines[-1]))
    return {k: np.array(sorted(v), dtype=np.int64) for k, v in out.items()}
