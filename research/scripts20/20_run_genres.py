#!/usr/bin/env python3
"""Round 20: run the round-19 doubling (10_doubling.analyze) and line-end/refrain/template (20_lineend.analyze)
tests on the genre corpora in data20/genres20.json, both on the natural lines and on the Voynich skeleton.
Imports the round-19 functions unchanged (100 within-page / line-order shuffle seeds, as in round 19).
Output: results20/genre_tests.json
"""
import sys, json, pathlib, importlib.util, traceback
BASE = pathlib.Path(__file__).resolve().parent.parent
S19 = BASE / "scripts19"
sys.path.insert(0, str(S19))
import common19 as C  # noqa: E402


def load(name, fn):
    spec = importlib.util.spec_from_file_location(name, S19 / fn)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


D = load("doubling19", "10_doubling.py")
E = load("lineend19", "20_lineend.py")
RES = BASE / "results20"
RES.mkdir(exist_ok=True)


def main():
    G = json.load(open(BASE / "data20" / "genres20.json"))
    only = sys.argv[1:] or list(G)
    out = {}
    for g in only:
        for view, key in (("natural", "tokens_natural"), ("pseudo", "tokens_pseudo")):
            nm = f"{g}:{view}"
            r = {"meta": G[g]["meta"]}
            try:
                T = C.Text(G[g][key], nm)
                r["n_tokens"], r["n_lines"] = int(T.n), int(len(set(T.ln)))
                r["doubling"] = D.analyze(T, nm, subsets=False, named=[])
                r["lineend"] = E.analyze(T, nm)
            except Exception:
                r["error"] = traceback.format_exc()
                print(nm, "ERROR", r["error"][-400:], flush=True)
            out[nm] = r
            if "error" not in r:
                s = r["doubling"]["stats"]["n_doubles"]
                print(nm, "doubles", s["real"], round(s["null_mean"] or 0, 1), s["z"], "| R", r["lineend"]["T2b_refrain"]["R"]["ratio"],
                      "| nenr", r["lineend"]["T2a_line_final"]["n_enriched"], "| tpl", r["lineend"]["T2c_verdict"], flush=True)
    json.dump(out, open(RES / ("genre_tests.json" if not sys.argv[1:] else "genre_tests_partial.json"), "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))


if __name__ == "__main__":
    main()
