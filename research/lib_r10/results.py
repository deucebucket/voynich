"""Results schema and writer shared by every rule-10 rerun.

    from lib_r10 import results as W
    doc = W.document("14r", prereg="scripts14r/PREREG14R_OPENER.md", cells=cells, config={...},
                     power={...}, gates=G.verdict(), pilot=False)
    W.write("results14r/eval_14r.json", doc)          # validates; refuses to overwrite

DOCUMENT (schema "lib_r10/results/v1")
    schema, round_id, prereg, pilot (bool), created (UTC ISO), git_commit, config {...},
    cells [CELL ...], controls_expected {name: text}, power {...}, gates {...}, runtime {...}, notes [...]
CELL (one statistic in one transcription x carving x spaces x stratum)
    transcription, carving, spaces, view, stratum, statistic, n_items,
    observed, null_mean, null_sd, z, ratio, diff, null_min, null_max, p_emp, p_floor, p_holm,
    holm_family_size, direction, n_seeds, null_kind, seed0, null_values [every draw],
    controls {control name: same null record incl. its null_values},
    optional: power {...}, gates {...}, not_applicable "reason", skipped "reason"

LEDGER COMPATIBILITY (tools/ledger): a cell and every control record hold `observed` + `null_mean` +
`null_sd` + `n_seeds` (a Numbers-sheet record: tools/ledger/numbers.py OBS/MEAN/SD/N keys) and
`null_values` (a Null Draws set: tools/ledger/results.py draw_sets, 10 to 5,000 finite numbers under a key
matching /null/).  test_results runs the ledger's own readers on a written document.  The ledger only
reads tracked files under results*/, so a real rerun writes to results<N>r/ (round key "<N>r", parsed by
tools/ledger/results.round_of_results) and needs a README row and a docs/ledger/grades.tsv grade like any
round.  Lists of cells longer than 3,000 are truncated by the ledger's reader: shard the file per
transcription if a grid is larger.

validate(doc) rejects: missing fields; null_values whose length differs from n_seeds; non-finite numbers;
any cell or control with fewer than 200 null draws (1,000 when null_kind is "label_permutation") or a
power curve with fewer than 30 seeds -- unless the document is declared pilot=True, in which case it is
written with "pilot": true at the top and must not be graded as evidence.
"""
import datetime
import json
import math
import pathlib
import subprocess

from . import paths
from . import nulls as N
from . import power as P

SCHEMA = "lib_r10/results/v1"
CELL_KEYS = ("transcription", "carving", "spaces", "view", "stratum", "statistic")
RECORD_KEYS = ("observed", "null_mean", "null_sd", "z", "ratio", "p_emp", "n_seeds", "null_kind", "null_values")
DOC_KEYS = ("schema", "round_id", "prereg", "pilot", "created", "git_commit", "config", "cells")


class SchemaError(ValueError):
    pass


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=paths.BASE,
                                       stderr=subprocess.DEVNULL).decode().strip()
    except Exception:  # noqa: BLE001 - outside git the field is simply unknown
        return None


def document(round_id, prereg, cells, config=None, power=None, gates=None, runtime=None, notes=None,
             pilot=False, controls_expected=None, extra=None):
    from . import controls as K
    doc = {"schema": SCHEMA, "round_id": str(round_id), "prereg": str(prereg) if prereg else None,
           "pilot": bool(pilot),
           "created": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
           "git_commit": git_commit(), "config": config or {}, "cells": cells,
           "controls_expected": controls_expected or dict(K.EXPECTED),
           "power": power or {}, "gates": gates or {}, "runtime": runtime or {}, "notes": notes or []}
    if extra:
        doc.update(extra)
    return doc


def _clean(o):
    """JSON-safe copy: numpy scalars to Python, NaN/inf to None, tuples to lists."""
    try:
        import numpy as np
        if isinstance(o, np.generic):
            o = o.item()
        elif isinstance(o, np.ndarray):
            o = o.tolist()
    except ImportError:  # pragma: no cover
        pass
    if isinstance(o, float):
        return o if math.isfinite(o) else None
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    return o


def _check_record(rec, where, pilot, errs):
    for k in RECORD_KEYS:
        if k not in rec:
            errs.append(f"{where}: missing {k}")
            return
    nv = rec["null_values"]
    if not isinstance(nv, list) or len(nv) != rec["n_seeds"]:
        errs.append(f"{where}: null_values length {len(nv) if isinstance(nv, list) else '?'} != n_seeds {rec['n_seeds']}")
    need = N.N_PERM if rec.get("null_kind") == "label_permutation" else N.N_SEEDS
    if not pilot and rec["n_seeds"] < need:
        errs.append(f"{where}: {rec['n_seeds']} null draws < {need} (method rule 10); declare pilot=True for a self-test")
    if rec["n_seeds"] > 5000:
        errs.append(f"{where}: more than 5,000 draws in one list (tools/ledger reads at most 5,000)")


def validate(doc):
    errs = []
    for k in DOC_KEYS:
        if k not in doc:
            errs.append(f"document: missing {k}")
    if doc.get("schema") != SCHEMA:
        errs.append(f"document: schema must be {SCHEMA}")
    pilot = bool(doc.get("pilot"))
    for i, c in enumerate(doc.get("cells", [])):
        where = f"cells[{i}] {c.get('transcription')}/{c.get('carving')}/{c.get('stratum')}/{c.get('statistic')}"
        for k in CELL_KEYS:
            if k not in c:
                errs.append(f"{where}: missing {k}")
        if c.get("not_applicable") or c.get("skipped"):
            continue
        _check_record(c, where, pilot, errs)
        for name, rec in (c.get("controls") or {}).items():
            if rec.get("skipped"):
                continue
            _check_record(rec, f"{where} control {name}", pilot, errs)
    pw = doc.get("power") or {}
    for name, curve in (pw.items() if isinstance(pw, dict) else []):
        if isinstance(curve, dict) and "curve" in curve and not pilot and curve.get("n_seeds", 0) < P.MIN_SEEDS:
            errs.append(f"power {name}: {curve.get('n_seeds')} seeds < {P.MIN_SEEDS}")
    if errs:
        raise SchemaError("; ".join(errs[:20]) + (f" (+{len(errs) - 20} more)" if len(errs) > 20 else ""))
    return True


def write(path, doc, overwrite=False):
    """Validate and write.  Refuses to overwrite an existing file unless overwrite=True (results quoted by
    a report must never be silently replaced)."""
    path = pathlib.Path(path)
    if not path.is_absolute():
        path = paths.BASE / path
    doc = _clean(doc)
    validate(doc)
    if path.exists() and not overwrite:
        raise FileExistsError(f"{path} exists; write a new file (or pass overwrite=True for a scratch path)")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    tmp.replace(path)
    return path


def load(path):
    with open(path) as f:
        doc = json.load(f)
    validate(doc)
    return doc
