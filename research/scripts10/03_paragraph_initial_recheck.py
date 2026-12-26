#!/usr/bin/env python3
"""Round 10b: re-run the paragraph-initial statistics on the corrected corpus (issue #103).
Writes results10b/paragraph_initial_recheck.json  (old = round-10 corpus, new = corpora10b).

Same code on both corpora.  Imports, does not reimplement:
  R14 positional profile      scripts14/positional  (profile.profile_stat via runner.run_profile,
                              features.annotate, positions.position_classes, nulls.against)
  The first-line / page-first table / gallows-initial rates were single-run probes in the
  issue threads (#99); they are implemented here once with R14's features.annotate (once-only =
  word count 1 in the corpus), R14's par_ids, lib10.groups, and R14's within_page null
  (lib10.null_dist), 30 seeds (R14 N_SEEDS, SEED0).  Run with <=4 workers."""
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts14"))
from positional import features, nulls  # noqa: E402
from positional.common import L, make_pool, par_ids  # noqa: E402
from positional.criteria import N_SEEDS, SEED0  # noqa: E402
from positional.runner import run_profile  # noqa: E402

GAL = ("t", "k", "p", "f")
POS = ("P_first", "PL1_rest", "L_first_nonpi", "L_middle", "L_last", "ALL")


def _paragraphs(tokens):
    pid = par_ids(tokens)
    pars = {}
    for i, p in enumerate(pid):
        if p is not None:
            pars.setdefault((tokens[i]["pg"], p), []).append(i)
    return [v for v in pars.values() if tokens[v[0]]["pi"]]


def first_line_stat(tokens):
    """once-only share by word position in a paragraph's first line (1..9, 10+) and in later lines."""
    F = features.annotate(tokens)
    once = F["once"]
    bins = {str(k): [] for k in list(range(1, 10)) + ["10+"]}
    later = []
    for idxs in _paragraphs(tokens):
        first_ln = tokens[idxs[0]]["ln"]
        pos = 0
        for i in idxs:
            if tokens[i]["ln"] == first_ln:
                pos += 1
                bins[str(pos) if pos < 10 else "10+"].append(once[i])
            else:
                later.append(once[i])
    out = {f"pos{k}|once": float(np.mean(v)) if v else float("nan") for k, v in bins.items()}
    out.update({f"pos{k}|n": float(len(v)) for k, v in bins.items()})
    out["later_lines|once"] = float(np.mean(later))
    out["later_lines|n"] = float(len(later))
    return out


def line_table_stat(tokens):
    """First line of a page / first line of a paragraph mid-page / ordinary / last line of a page /
    last line of a paragraph mid-page: n lines, share starting with a gallows, once-only share,
    words per line."""
    F = features.annotate(tokens)
    once = F["once"]
    lines = L.groups(tokens, "ln")
    pid = par_ids(tokens)
    page_first, page_last = set(), set()
    for pg in L.groups(tokens, "pg"):
        page_first.add(tokens[pg[0]]["ln"])
        page_last.add(tokens[pg[-1]]["ln"])
    par_first = set()
    pars = {}
    for k, ln in enumerate(lines):
        p = pid[ln[0]]
        if p is not None:
            pars.setdefault((tokens[ln[0]]["pg"], p), []).append(k)
    par_last_pi = set()
    for ks in pars.values():
        if tokens[lines[ks[0]][0]]["pi"]:
            par_first.add(tokens[lines[ks[0]][0]]["ln"])
            par_last_pi.add(tokens[lines[ks[-1]][0]]["ln"])
    cats = {k: [] for k in ("first_line_of_page", "first_line_of_paragraph_mid_page", "ordinary_lines",
                            "last_line_of_page", "last_line_of_paragraph_mid_page")}
    # categories overlap by design as in the #99 table: "ordinary" = neither page-first nor paragraph-first
    for ln in lines:
        name = tokens[ln[0]]["ln"]
        if name in page_first:
            cats["first_line_of_page"].append(ln)
        else:
            if name in par_first:
                cats["first_line_of_paragraph_mid_page"].append(ln)
            else:
                cats["ordinary_lines"].append(ln)
            if name in page_last:
                cats["last_line_of_page"].append(ln)
            elif name in par_last_pi:
                cats["last_line_of_paragraph_mid_page"].append(ln)
    # page-last lines that are also page-first (one-line pages) are counted once, as page-first
    out = {}
    for k, ls in cats.items():
        toks = [i for ln in ls for i in ln]
        out[f"{k}|n_lines"] = float(len(ls))
        out[f"{k}|gallows_start"] = float(np.mean([tokens[ln[0]]["u"][0] in GAL for ln in ls]))
        out[f"{k}|once"] = float(np.mean([once[i] for i in toks]))
        out[f"{k}|words_per_line"] = float(len(toks) / len(ls))
    return out


def gallows_rates_stat(tokens):
    """Tokens whose first unit is a gallows letter (t k p f), and o+gallows: share that are line-initial
    and paragraph-initial."""
    out = {}
    for name, pred in (("gallows_initial", lambda t: t["u"][0] in GAL),
                       ("o_plus_gallows", lambda t: len(t["u"]) > 1 and t["u"][0] == "o" and t["u"][1] in GAL)):
        sel = [t for t in tokens if pred(t)]
        out[f"{name}|n"] = float(len(sel))
        out[f"{name}|line_initial"] = float(np.mean([t["li"] for t in sel]))
        out[f"{name}|paragraph_initial"] = float(np.mean([t["pi"] for t in sel]))
    out["all|n_paragraph_initial"] = float(sum(t["pi"] for t in tokens))
    out["all|n_tokens"] = float(len(tokens))
    return out


def run(version, pool):
    tokens = L.load_corpus("voynich_running", version=version)
    res = {"n_tokens": len(tokens), "n_paragraph_initial": sum(t["pi"] for t in tokens)}
    res["r14_profile"] = run_profile(tokens, pool, kinds=["within_page", "same_line_position"], positions=POS)
    keep = ("real", "null_mean", "null_sd", "z")
    for name, fn in (("first_line_once_by_position", first_line_stat), ("line_table", line_table_stat),
                     ("gallows_rates", gallows_rates_stat)):
        raw = L.null_dist(fn, tokens, "within_page", n_seeds=N_SEEDS, seed0=SEED0, pool=pool)
        res[name] = {"within_page": {k: {f: v[f] for f in keep} for k, v in raw.items()}}
    return res


def main():
    out = {"seeds": N_SEEDS, "seed0": SEED0, "null": "within_page (R14 profile also same_line_position)"}
    with make_pool() as pool:
        out["old"] = run(None, pool)
        out["new"] = run("10b", pool)
    # side by side: real values
    def sbs(block, kind="within_page"):
        o = out["old"][block][kind]
        n = out["new"][block][kind]
        return {k: {"old": o[k]["real"], "new": n[k]["real"], "old_z": o[k]["z"], "new_z": n[k]["z"]} for k in o if k in n}
    out["side_by_side"] = {b: sbs(b) for b in ("first_line_once_by_position", "line_table", "gallows_rates")}
    out["side_by_side"]["r14_profile"] = {
        k: {"old": out["old"]["r14_profile"]["within_page"][k]["real"], "new": out["new"]["r14_profile"]["within_page"][k]["real"],
            "old_z": out["old"]["r14_profile"]["within_page"][k]["z"], "new_z": out["new"]["r14_profile"]["within_page"][k]["z"]}
        for k in out["old"]["r14_profile"]["within_page"] if k.endswith("|once") or k.endswith("|rare") or k.endswith("|n")}
    path = BASE / "results10b" / "paragraph_initial_recheck.json"
    path.write_text(json.dumps(out, indent=1, default=float))
    print("written", path)


if __name__ == "__main__":
    main()
