"""Turns the result files into criterion verdicts and markdown tables."""
import json

from .common import RESULTS
from .criteria import MIN_SPLIT_N, Z, Z_SPLIT

BONF_Z = 4.8
KINDS = ["within_line", "within_page", "within_paragraph", "same_line_position"]
SHORT = {"within_line": "line", "within_page": "page", "within_paragraph": "par",
         "same_line_position": "pos"}


def load(name):
    p = RESULTS / name
    return json.loads(p.read_text()) if p.exists() else None


def z(res, kind, key):
    v = res.get(kind, {}).get(key)
    return None if v is None else v["z"]


def real(res, key):
    for kind in res:
        if key in res[kind]:
            return res[kind][key]["real"]
    return None


def fz(v):
    return "n/a" if v is None else f"{v:+.1f}"


def passes(res, key, kinds, thr=Z, sign=1):
    zs = [z(res, k, key) for k in kinds]
    return all(v is not None and sign * v > thr for v in zs)


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def position_rows(res, positions, metrics, kinds=KINDS):
    rows = []
    for pos in positions:
        n = real(res, f"all|{pos}|n")
        for m in metrics:
            key = f"all|{pos}|{m}"
            r = real(res, key)
            if r is None:
                continue
            rows.append([pos, int(n), m, f"{r:.3f}"]
                        + [f"{res[k][key]['null_mean']:.3f} ({fz(res[k][key]['z'])})" for k in kinds])
    return rows


def glyph_hits(res, positions, thr=BONF_Z):
    """Glyph-by-position cells with |z| > thr against BOTH within_line and within_page."""
    hits = []
    for key, v in res["within_page"].items():
        sub, pos, m = key.split("|")
        if not (m.startswith("g1:") or m.startswith("gL:")) or pos not in positions:
            continue
        zl, zp = z(res, "within_line", key), v["z"]
        if zl is None or zp is None or abs(zl) <= thr or abs(zp) <= thr or zl * zp < 0:
            continue
        hits.append({"position": pos, "edge": "first" if m[1] == "1" else "last", "glyph": m[3:],
                     "share": v["real"], "page_null": v["null_mean"], "z_page": zp, "z_line": zl,
                     "z_pos": z(res, "same_line_position", key)})
    hits.sort(key=lambda h: -abs(h["z_page"]))
    return hits


def split_rows(res, subsets, pos="P_first", metric="once"):
    rows = []
    for s in subsets:
        key = f"{s}|{pos}|{metric}"
        n = real(res, f"{s}|{pos}|n")
        if real(res, key) is None:
            rows.append([s, int(n or 0), "too few", "", "", "", ""])
            continue
        rows.append([s, int(n), f"{real(res, key):.3f}"] + [fz(z(res, k, key)) for k in KINDS])
    return rows


def c5_verdict(res, subsets):
    out = {}
    for s in subsets:
        n = real(res, f"{s}|P_first|n") or 0
        zz = z(res, "within_page", f"{s}|P_first|once")
        thr = Z if s in ("cuA", "cuB") else Z_SPLIT
        out[s] = {"n": int(n), "z_page": zz,
                  "judged": n >= MIN_SPLIT_N and zz is not None,
                  "pass": n >= MIN_SPLIT_N and zz is not None and zz > thr}
    return out
