#!/usr/bin/env python3
"""Round 47 shared code (prereg scripts47/PREREG47_LINE_HYBRIDS.md).

Reuses round 37 unchanged: common37 (fingerprint M1-M24), sim37 (base families).
Adds the line utilities of Part A and the four text-only line metrics X1-X4.
"""
import sys, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts37"))
import common37 as C  # noqa: E402

L = C.L
RES = BASE / "results47"
RES.mkdir(exist_ok=True)
G_UNITS = ("m", "g")
GALLOWS = {"k", "t", "p", "f", "cth", "ckh", "cph", "cfh", "tch", "kch", "pch", "fch"}
XMETRICS = ["lf_fullness", "lf_G_share", "lf_len_ratio", "li_len_ratio"]
XLABELS = {"lf_fullness": "X1 line fullness before G-final word (pre(G) - pre(O))",
           "lf_G_share": "X2 share of lines ending in m/g",
           "lf_len_ratio": "X3 line-final / line-middle word length",
           "li_len_ratio": "X4 line-first (non-paragraph) / line-middle word length"}


def lclass(u):
    last = u[-1]
    if last in G_UNITS:
        return "G"
    if last == "y":
        return "Y"
    return "O"


def line_table(tokens):
    """Per line: dict(idx, pg, eligible, cls, pre_raw, tot_raw, pi_first). Eligible as prereg:
    paragraph text, >= 3 words, not the paragraph's last line, no @ unit in the last word."""
    lines = L.groups(tokens, "ln")
    last_line_of_par = {}
    for k, idx in enumerate(lines):
        last_line_of_par[tokens[idx[0]].get("par")] = k
    rows = []
    for k, idx in enumerate(lines):
        t0, tl = tokens[idx[0]], tokens[idx[-1]]
        n = len(idx)
        lens = [len(tokens[i]["u"]) for i in idx]
        elig = (t0.get("lt", "paragraph") == "paragraph" and n >= 3
                and last_line_of_par.get(t0.get("par")) != k
                and not any(x.startswith("@") for x in tl["u"]))
        rows.append(dict(k=k, idx=idx, pg=t0["pg"], ln=t0["ln"], eligible=bool(elig), cls=lclass(tl["u"]),
                         pre_raw=float(sum(lens[:-1]) + (n - 1)), tot_raw=float(sum(lens) + (n - 1)),
                         pi_first=bool(t0.get("pi")), n=n))
    # page medians over eligible lines
    med = collections.defaultdict(list)
    for r in rows:
        if r["eligible"]:
            med[r["pg"]].append(r["tot_raw"])
    med = {p: float(np.median(v)) for p, v in med.items()}
    for r in rows:
        m = med.get(r["pg"])
        r["pre"] = r["pre_raw"] / m if m else float("nan")
    return rows


def xmetrics(tokens, rows=None):
    rows = line_table(tokens) if rows is None else rows
    E = [r for r in rows if r["eligible"]]
    out = {}
    pg = np.array([r["pre"] for r in E])
    cls = np.array([r["cls"] for r in E])
    out["lf_fullness"] = float(pg[cls == "G"].mean() - pg[cls == "O"].mean()) if (cls == "G").sum() >= 3 and (cls == "O").sum() >= 3 else float("nan")
    out["lf_G_share"] = float((cls == "G").mean()) if len(E) else float("nan")
    lf, mid, li = [], [], []
    for r in E:
        idx = r["idx"]
        lf.append(len(tokens[idx[-1]]["u"]))
        mid += [len(tokens[i]["u"]) for i in idx[1:-1]]
        if not r["pi_first"]:
            li.append(len(tokens[idx[0]]["u"]))
    mm = np.mean(mid) if mid else float("nan")
    out["lf_len_ratio"] = float(np.mean(lf) / mm) if lf else float("nan")
    out["li_len_ratio"] = float(np.mean(li) / mm) if li else float("nan")
    out["n_eligible"] = len(E)
    return out


def perm_within_page(stat_fn, labels, pages, n_perm, seed):
    """Null for a label statistic: labels permuted among lines of the same page."""
    rng = np.random.default_rng(seed)
    labels = np.asarray(labels)
    groups = collections.defaultdict(list)
    for i, p in enumerate(pages):
        groups[p].append(i)
    groups = [np.array(v) for v in groups.values() if len(v) > 1]
    obs = stat_fn(labels)
    null = np.empty(n_perm)
    lab = labels.copy()
    for b in range(n_perm):
        for g in groups:
            lab[g] = labels[g][rng.permutation(len(g))]
        null[b] = stat_fn(lab)
    null = null[~np.isnan(null)]
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    z = (obs - mu) / sd if sd > 0 else float("nan")
    p = float((np.sum(np.abs(null - mu) >= abs(obs - mu)) + 1) / (len(null) + 1))
    return dict(obs=float(obs), null_mean=mu, null_sd=sd, z=float(z), p_two_sided=p, n_perm=int(len(null)))
