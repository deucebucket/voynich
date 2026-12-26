"""Paths, lib10 import, corpus loading, small shared helpers."""
import json
import os
import math
import multiprocessing
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

RESULTS = BASE / "results14"
CONTROLS = ["latin_bede", "latin_caesar", "italian_dante", "italian_prose"]


def load(name, seg="pseudo"):
    return L.load_corpus(name, seg=seg)


def load_merged():
    """voynich_running with the transcription's uncertain spaces joined (cross-check
    for issue #65; the spacing tests themselves live in scripts12/)."""
    return L.merge_uncertain_spaces(L.load_corpus("voynich_running"))


def par_ids(tokens):
    """Paragraph id per token.  Voynich tokens carry `par`; for the controls a new
    paragraph starts at every `pi` token or page change."""
    if any(t.get("par") for t in tokens):
        return [t.get("par") for t in tokens]
    out, k, pg = [], 0, object()
    for t in tokens:
        if t["pi"] or t["pg"] != pg:
            k += 1
            pg = t["pg"]
        out.append(k)
    return out


def page_order(tokens):
    order = {}
    for t in tokens:
        order.setdefault(t["pg"], len(order))
    return order


N_WORKERS = 4      # controller's cap for the shared machine (2026-11-18)


def _single_thread():
    for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[k] = "1"


def make_pool():
    _single_thread()
    return multiprocessing.Pool(min(N_WORKERS, multiprocessing.cpu_count()),
                                initializer=_single_thread)


def _clean(o):
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        return None
    if hasattr(o, "item"):
        return _clean(o.item())
    return o


def save(name, obj):
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / name
    path.write_text(json.dumps(_clean(obj), indent=1, ensure_ascii=False))
    return path
