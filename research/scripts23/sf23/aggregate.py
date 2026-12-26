"""Read the per-job JSONL logs and apply the preregistered pass rules."""
import json, collections
from . import stats

METRICS = ("held", "fit", "drop", "frame", "core", "struct", "stab", "agree", "gold_ari", "gold_acc", "rare", "mu", "used")
Z_MIN = 3.0


def load(path):
    """{(corpus, U, S, R, P, H, cond): {seed: record}}, plus the list of error records."""
    cells, errors = collections.defaultdict(dict), []
    for line in open(path):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if "error" in r:
            errors.append(r)
            continue
        *key, seed = r["job"]
        cells[tuple(key)][seed] = r
    return cells, errors


def col(cell, m):
    return [cell[s].get(m) for s in sorted(cell)]


def summary(cell):
    out = {m: stats.msd([v for v in col(cell, m) if v is not None]) for m in METRICS}
    return {m: (round(v["mean"], 5) if v["mean"] is not None else None, round(v["sd"], 5) if v["sd"] is not None else None)
            for m, v in out.items()} | {"n": len(cell)}


def paired(a, b, m):
    seeds = [s for s in sorted(a) if s in b and a[s].get(m) is not None and b[s].get(m) is not None]
    return stats.paired_ci([a[s][m] for s in seeds], [b[s][m] for s in seeds]) if len(seeds) > 1 else None


def versus(real, null, m, unit_interval=False):
    """z of real against a null for metric m, with the saturation flag for [0,1] scores."""
    x, y = [v for v in col(real, m) if v is not None], [v for v in col(null, m) if v is not None]
    if not x or not y:
        return {"z": None, "beats": False}
    z = stats.z_pooled(x, y)
    rm, nm = sum(x) / len(x), sum(y) / len(y)
    sat = bool(unit_interval and stats.saturated(rm, nm))
    return {"z": None if z is None else round(z, 2), "real": round(rm, 5), "null": round(nm, 5), "saturated": sat,
            "beats": bool(z is not None and z >= Z_MIN and not sat)}


def above(ci):
    return bool(ci is not None and ci["lo"] > 0)


def r4(ci):
    return None if ci is None else {k: (round(v, 5) if isinstance(v, float) else v) for k, v in ci.items()}
