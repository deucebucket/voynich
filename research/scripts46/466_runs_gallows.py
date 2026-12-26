#!/usr/bin/env python3
"""Descriptive extras on the held-out lines: run lengths of e and i (does the model keep 'ee',
'eee', 'ii', 'iii'?) and the gallows / bench sub-matrix of the confusion.

Run lengths: every maximal run of e (or i) in a ZL word is matched to the model word at the same
word position when the line has the same number of words in both readings (other lines skipped);
the model's run is the longest run of the same letter in that word.
Writes results46/runs_gallows46.json.
"""
import collections
import json
import re
import common46 as C

GALLOWS = ["k", "t", "p", "f", "cth", "ckh", "cph", "cfh", "ch", "sh"]


def to_units(display):
    s = display
    for k, v in sorted(C.MULTI.items(), key=lambda kv: -len(kv[0])):
        s = s.replace(k, v)
    s = re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m.group(1))), s)
    return s


def main():
    meta = {l["id"]: l for l in json.loads((C.RESULTS / "lines46.json").read_text())["lines"]}
    T = json.loads((C.RESULTS / "heldout_transcription.json").read_text())["lines"]
    runs = {c: collections.Counter() for c in "ei"}
    lines_used = 0
    for t in T:
        zw, mw = meta[t["line"]]["zl"].split(), to_units(t["model"]).split()
        if len(zw) != len(mw):
            continue
        lines_used += 1
        for z, m in zip(zw, mw):
            for c in "ei":
                mr = max((len(x) for x in re.findall(f"{c}+", m)), default=0)
                for r in re.findall(f"{c}+", z):
                    runs[c][(len(r), mr)] += 1
    conf = json.loads((C.RESULTS / "confusion46.json").read_text())
    sub = {}
    for key, v in conf["matrix"].items():
        a, b = key.split("->")
        if a in GALLOWS and (b in GALLOWS or b in ("<del>",)):
            sub[key] = v
    pu = {k: v for k, v in conf["per_unit"].items() if k in GALLOWS + ["e", "i", "c", "h", "<sp>"]}
    out = dict(lines_with_equal_word_count=lines_used,
               e_runs={f"zl {a} -> model {b}": n for (a, b), n in sorted(runs["e"].items())},
               i_runs={f"zl {a} -> model {b}": n for (a, b), n in sorted(runs["i"].items())},
               e_run_exact_share={a: sum(n for (x, y), n in runs["e"].items() if x == a and y == a) /
                                  max(1, sum(n for (x, y), n in runs["e"].items() if x == a)) for a in (1, 2, 3)},
               i_run_exact_share={a: sum(n for (x, y), n in runs["i"].items() if x == a and y == a) /
                                  max(1, sum(n for (x, y), n in runs["i"].items() if x == a)) for a in (1, 2, 3)},
               gallows_bench_confusions=dict(sorted(sub.items(), key=lambda kv: -kv[1])),
               per_unit_selected=pu)
    C.dump(C.RESULTS / "runs_gallows46.json", out)
    print(json.dumps({k: out[k] for k in ("lines_with_equal_word_count", "e_run_exact_share", "i_run_exact_share")}, indent=1))


if __name__ == "__main__":
    main()
