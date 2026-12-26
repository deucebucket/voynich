"""Headline statistics: results-JSON null records matched to the z values the reports state.

A *record* is any JSON object holding an observed value, a null mean and a null sd (the project's
own-shuffle convention: real/obs + null_mean + null_sd [+ n_seeds, z, ratio]). A *mention* is a
z value written in a report (`z=+3.91`, `z -115`, `z(wo_res1) = -3.677`). A record is matched to a
mention when (obs - mean) / sd, recomputed here, rounds to the stated value at the stated
precision. Nothing is estimated: unmatched mentions are kept as report-text-only rows with empty
observed/null cells, and no number is ever filled in that is not in a file.
"""
import json
import math
import os
import re

from . import mdtext as md

OBS_KEYS = ("real", "obs", "observed", "voynich", "value", "stat", "T", "R", "D", "overlap")
MEAN_KEYS = ("null_mean", "shuffle_mean", "mean_null", "null_mu", "D_null_mean")
SD_KEYS = ("null_sd", "shuffle_sd", "sd_null", "null_std")
N_KEYS = ("n_seeds", "n_null", "n_perm", "n_rep", "seeds", "n_shuffles")
MAX_FILE = 25_000_000
MAX_RECORDS_PER_FILE = 40_000
MAX_LIST = 3000

Z_RX = re.compile(r"(?<![A-Za-z0-9_])z(?:\s?\([^)\n]{0,40}\)|_[A-Za-z0-9]+)?\s*(?:=|:|≈|~)?\s*\(?"
                  r"([+\-−–]?\d+(?:\.\d+)?)(?![\d.]*\s*%)")
NUM_RX = re.compile(r"(?<![\w.])[+\-−–]?\d+(?:,\d{3})*(?:\.\d+)?(?![\w])")


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _first(d, keys):
    for k in keys:
        if k in d and _num(d[k]):
            return k, d[k]
    return None, None


def records_in(obj, file, out=None, path="$"):
    """Yield null records from a parsed JSON object (depth-first, file order)."""
    out = [] if out is None else out
    stack = [(obj, path)]
    while stack and len(out) < MAX_RECORDS_PER_FILE:
        o, p = stack.pop()
        if isinstance(o, dict):
            mk, mean = _first(o, MEAN_KEYS)
            sk, sd = _first(o, SD_KEYS)
            ok, obs = _first(o, OBS_KEYS)
            if mk and sk and ok and sd > 0:
                nk, n = _first(o, N_KEYS)
                if n is None:
                    for lk in ("null", "nulls", "null_values", "null_dist"):
                        if isinstance(o.get(lk), list) and o[lk] and all(_num(x) for x in o[lk][:50]):
                            n, nk = len(o[lk]), f"len({lk})"
                            break
                zk, zs = _first(o, ("z",))
                out.append({"file": file, "path": p, "obs": float(obs), "obs_key": ok, "mean": float(mean),
                            "mean_key": mk, "sd": float(sd), "sd_key": sk, "n": n, "n_key": nk,
                            "z_stored": zs, "ratio_stored": o.get("ratio") if _num(o.get("ratio")) else None,
                            "p_holm": o.get("p_holm") if _num(o.get("p_holm")) else None,
                            "z_calc": (obs - mean) / sd})
            items = list(o.items())
            for k, v in reversed(items):
                if isinstance(v, (dict, list)):
                    stack.append((v, f"{p}.{k}" if re.fullmatch(r"[A-Za-z_][\w-]*", str(k)) else f"{p}[{json.dumps(k)}]"))
        elif isinstance(o, list):
            for i in range(min(len(o), MAX_LIST) - 1, -1, -1):
                v = o[i]
                if isinstance(v, (dict, list)):
                    stack.append((v, f"{p}[{i}]"))
    return out


def round_records(root, results_dirs, files):
    recs = []
    for d in results_dirs:
        for f in files:
            if not (f.startswith(d + "/") and f.endswith(".json")):
                continue
            full = root / f
            try:
                if os.path.getsize(full) > MAX_FILE:
                    continue
                obj = json.loads(full.read_text(encoding="utf-8"))
            except Exception:
                continue
            recs.extend(records_in(obj, f))
    return recs


def _decimals(tok):
    return len(tok.split(".")[1]) if "." in tok else 0


def _tofloat(tok):
    return float(tok.replace("−", "-").replace("–", "-").replace(",", ""))


def z_mentions(text, source):
    """[(value, decimals, context, source)] for z values written in `text`."""
    t = md.plain(text)
    out = []
    for m in Z_RX.finditer(t):
        tok = m.group(1)
        d = _decimals(tok)
        v = _tofloat(tok)
        if d == 0 and abs(v) < 10:
            continue                       # bare small integers are too ambiguous ("z 3")
        pre = t[max(0, m.start() - 110):m.start()]
        cut = max(pre.rfind("|"), pre.rfind(";"), pre.rfind(". "))
        if cut >= 0:
            pre = pre[cut + 1:]
        post = t[m.end():m.end() + 25]
        cut = min([i for i in (post.find("|"), post.find(";"), post.find(". ")) if i >= 0] or [len(post)])
        out.append({"value": v, "decimals": d, "signed": tok[0] in "+-−–", "text": tok,
                    "context": (pre + t[m.start():m.end()] + post[:cut]).strip(),
                    "wide": t[max(0, m.start() - 200):m.end() + 80].strip(), "source": source})
    return out


def _near(ctx, x):
    for tok in NUM_RX.findall(ctx):
        try:
            v = _tofloat(tok)
        except ValueError:
            continue
        d = _decimals(tok)
        if len(re.sub(r"\D", "", tok).lstrip("0")) < 2:
            continue                       # one significant digit ("1", "0.5") proves nothing
        if abs(v - x) <= 0.5 * 10 ** -d + 1e-9 and (d > 0 or abs(x - round(x)) < 1e-9):
            return True
    return False


def tolerance(decimals):
    return 0.5 * 10 ** -decimals + 1e-9


def match(mentions, records):
    """Pair each mention with its best record. Returns list of (mention, record|None, method)."""
    used = set()
    seen = set()
    out = []
    for mt in mentions:
        key = (mt["value"], mt["decimals"])
        if key in seen:
            continue
        seen.add(key)
        tol = tolerance(mt["decimals"])
        best, best_score = None, -1
        for r in records:
            zc = r["z_calc"]
            if abs(zc - mt["value"]) > tol:
                continue
            rid = (r["file"], r["path"])
            if rid in used:
                continue
            score = 0
            ctx = Z_RX.sub(" ", mt["context"])
            if _near(ctx, r["obs"]):
                score += 4
            elif r["mean"] and _near(ctx, r["obs"] / r["mean"]) and abs(r["obs"] / r["mean"]) > 0.05:
                score += 4
            if _near(ctx, r["mean"]):
                score += 2
            if r["z_stored"] is not None and abs(r["z_stored"] - zc) <= max(tol, 1e-6):
                score += 1
            if r["n"] is not None and r["n"] >= 30:
                score += 1
            if score > best_score:
                best, best_score = r, score
        if best is not None and best_score < 4:
            best = None
        if best is None:
            out.append((mt, None, "report text only: no results-JSON record both recomputes to this z and has its observed value stated alongside"))
            continue
        used.add((best["file"], best["path"]))
        method = ("results JSON; recomputed z matches the stated z and the observed value (or obs/null "
                  "ratio) stated in the same clause")
        out.append((mt, best, method))
    return out


def prereg_threshold(texts):
    """A z threshold written in the round's preregistration(s), if exactly one value is stated.
    Returns (value, snippet) or (None, reason)."""
    found = {}
    rx = re.compile(r"\|?\s*z\s*\|?\s*(?:>=|≥|>)\s*(\d+(?:\.\d+)?)")
    for name, text in texts:
        t = md.plain(text)
        for m in rx.finditer(t):
            v = float(m.group(1))
            if 1.0 <= v <= 10:
                found.setdefault(v, f"{name}: '...{t[max(0, m.start()-60):m.end()+20].strip()}...'")
    if len(found) == 1:
        v, snip = next(iter(found.items()))
        return v, snip
    if not found:
        return None, "no z threshold written in the preregistration"
    return None, "preregistration states several z thresholds: " + ", ".join(str(v) for v in sorted(found))
