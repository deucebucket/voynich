"""Shared paths and small helpers.  Everything imports lib10 through here."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, pathlib, collections
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts10"))
import lib10 as L  # noqa: E402

RES = ROOT / "results13"
RES.mkdir(exist_ok=True)
LANGS = ["latin_bede", "latin_caesar", "italian_dante", "italian_prose"]
CORPORA = ["voynich_running"] + LANGS
N_SEEDS = 30


def save(name, obj):
    p = RES / name
    p.write_text(json.dumps(obj, indent=1, default=_js))
    return p


def _js(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (set, tuple)):
        return list(o)
    raise TypeError(type(o))


def summ(real, vals):
    """real vs a list of null values -> mean, sd, z, ratio (lib10.null_dist fields)."""
    v = np.asarray(vals, float)
    m, s = float(v.mean()), float(v.std(ddof=1)) if len(v) > 1 else 0.0
    return {"real": float(real), "null_mean": m, "null_sd": s,
            "z": (float(real) - m) / s if s > 0 else None,
            "ratio": float(real) / m if m > 0 else None,
            "null_min": float(v.min()), "null_max": float(v.max()), "n_seeds": len(v)}


def type_table(tokens):
    """Type-level table: units (tuple), token count, positional behaviour.

    pos columns: share line-initial, share line-final, share paragraph-initial,
    mean relative position in line (0 = first word, 1 = last word).
    """
    lines = L.groups(tokens, "ln")
    rel = np.zeros(len(tokens))
    for idx in lines:
        n = len(idx)
        for j, i in enumerate(idx):
            rel[i] = j / (n - 1) if n > 1 else 0.5
    acc = collections.OrderedDict()
    for i, t in enumerate(tokens):
        a = acc.get(t["w"])
        if a is None:
            a = acc[t["w"]] = [tuple(t["u"]), 0, 0, 0, 0, 0.0]
        a[1] += 1; a[2] += t["li"]; a[3] += t["lf"]; a[4] += t["pi"]; a[5] += rel[i]
    words = list(acc)
    units = [acc[w][0] for w in words]
    cnt = np.array([acc[w][1] for w in words], float)
    raw = np.array([acc[w][2:] for w in words], float)
    return {"words": words, "units": units, "count": cnt, "pos_sums": raw}


def retokenize(tokens, fn):
    """Copy of tokens with units replaced by fn(units) (w rebuilt)."""
    out = []
    for t in tokens:
        t = dict(t)
        u = list(fn(t["u"]))
        t["u"], t["w"] = u, "".join(u)
        out.append(t)
    return out
