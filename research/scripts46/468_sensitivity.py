#!/usr/bin/env python3
"""Sensitivity (descriptive, not preregistered): held-out CER without the two test pages whose
round-17 line mapping is shifted by one line (results46/line_shift46.json: f35r, f57r), with the
same page-block bootstrap as 464.  Writes results46/sensitivity46.json."""
import json
import re
import numpy as np
import common46 as C


def back(s):
    for k, v in sorted(C.MULTI.items(), key=lambda kv: -len(kv[0])):
        s = s.replace(k, v)
    return re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m.group(1))), s)


def ci(rows, nospace):
    pages = sorted({p for p, _, _ in rows})
    E = {p: 0 for p in pages}; Nn = {p: 0 for p in pages}
    for p, h, r in rows:
        if nospace:
            h, r = h.replace(" ", ""), r.replace(" ", "")
        E[p] += C.lev(h, r); Nn[p] += len(r)
    e = np.array([E[p] for p in pages], float); n = np.array([Nn[p] for p in pages], float)
    rng = np.random.default_rng(C.SEED)
    bs = [e[i].sum() / n[i].sum() for i in (rng.integers(0, len(pages), len(pages)) for _ in range(2000))]
    return dict(cer=float(e.sum() / n.sum()), ci95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], n_pages=len(pages))


def main():
    L = {l["id"]: l for l in json.loads((C.RESULTS / "lines46.json").read_text())["lines"]}
    T = json.loads((C.RESULTS / "heldout_transcription.json").read_text())["lines"]
    bad = {p for p, v in json.loads((C.RESULTS / "line_shift46.json").read_text())["flagged"].items() if v["split"] == "test"}
    keep = [t for t in T if t["page"] not in bad]
    zl = [(t["page"], back(t["model"]), L[t["line"]]["zl"]) for t in keep]
    rf = [(t["page"], back(t["model"]), C.fold_rf(L[t["line"]]["rf"])) for t in keep]
    y = [(t["page"], C.fold_rf(L[t["line"]]["rf"]), L[t["line"]]["zl"]) for t in keep]
    w = lambda rows: 1 - sum(C.lev(h.split(), r.split()) for _, h, r in rows) / sum(len(r.split()) for _, _, r in rows)
    out = dict(excluded_pages=sorted(bad), n_lines=len(keep),
               vs_zl=dict(with_spaces=ci(zl, False), glyph_only=ci(zl, True)),
               vs_rf1b_folded=dict(with_spaces=ci(rf, False), glyph_only=ci(rf, True)),
               Y_rf1b_folded_vs_zl=dict(with_spaces=ci(y, False), glyph_only=ci(y, True)),
               word_acc=dict(model_vs_zl=w(zl), rf1b_vs_zl=w(y)))
    conf, nref = {}, {}
    for _, h, r in zl:
        for c in r:
            nref[C.unit_name(c)] = nref.get(C.unit_name(c), 0) + 1
        for op, a, b, _, _ in C.levenshtein_ops(h, r)[1]:
            if op == "=":
                continue
            k = f"{C.unit_name(b) if b else '<ins>'}->{C.unit_name(a) if a else '<del>'}"
            conf[k] = conf.get(k, 0) + 1
    out["confusion_top30"] = sorted(conf.items(), key=lambda kv: -kv[1])[:30]
    out["substitutions_top20"] = [kv for kv in sorted(conf.items(), key=lambda kv: -kv[1]) if "<" not in kv[0]][:20]
    out["unit_error_rate"] = {u: round(sum(v for k, v in conf.items() if k.split("->")[0] == u) / n, 4)
                              for u, n in sorted(nref.items(), key=lambda kv: -kv[1])}
    C.dump(C.RESULTS / "sensitivity46.json", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
