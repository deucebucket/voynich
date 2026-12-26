"""Round 22 shared paths and helpers (Voynich-specific glue around the generic tools/glyphs)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "4")
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
RESULTS = BASE / "results22"
WORK = RESULTS / "work"            # intermediate runs (control, rohonc, voynich run directory)
sys.path.insert(0, str(BASE / "tools"))
sys.path.insert(0, str(BASE / "scripts10"))
N_WORKERS = 4
SEED = 20261120
NULL_SEEDS = 30


def dump(path, obj):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=float))


def match_lines(n_img, n_ref, skip=0.7):
    """Monotone matching of image lines to reference lines by length (number of glyph candidates
    vs number of reference symbols).  Returns [(image index, reference index)]."""
    import math
    A, B = len(n_img), len(n_ref)
    INF = 1e18
    D = [[INF] * (B + 1) for _ in range(A + 1)]
    bk = [[None] * (B + 1) for _ in range(A + 1)]
    D[0][0] = 0
    for i in range(A + 1):
        for j in range(B + 1):
            if D[i][j] >= INF:
                continue
            if i < A and D[i][j] + skip < D[i + 1][j]:
                D[i + 1][j], bk[i + 1][j] = D[i][j] + skip, (i, j, 0)
            if j < B and D[i][j] + skip < D[i][j + 1]:
                D[i][j + 1], bk[i][j + 1] = D[i][j] + skip, (i, j, 0)
            if i < A and j < B:
                c = abs(math.log((n_img[i] + 1) / (n_ref[j] + 1)))
                if D[i][j] + c < D[i + 1][j + 1]:
                    D[i + 1][j + 1], bk[i + 1][j + 1] = D[i][j] + c, (i, j, 1)
    out = []
    i, j = A, B
    while i or j:
        pi, pj, m = bk[i][j]
        if m:
            out.append((pi, pj))
        i, j = pi, pj
    return out[::-1]
