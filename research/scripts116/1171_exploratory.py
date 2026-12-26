#!/usr/bin/env python3
"""Round 116 exploratory (after the preregistered scoring; not a claim): typing the round 116 segments by the ZL
unit aligned to them in the reconciliation (1169), instead of by template, on the gold windows; and the share of
segments that are the right glyph in the right box, for every method.
Output: results116/exploratory.json
"""
import json
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib116 as L  # noqa: E402
import score116 as SC  # noqa: E402
S7 = __import__("1167_score")


def main():
    wins, G = S7.gold_windows()
    G = {w: g for w, g in G.items() if g}
    need = {wins[w]["line"] for w in G}
    segs = {}
    for r in L.read_jsonl_gz(L.DATA / "ink_glyphs" / "ink_glyphs.jsonl.gz"):
        if r["line"] in need:
            segs[r["line"]] = r["segs"]
    out = {}
    for name, f in (("template", lambda s: s["t"]), ("zl_aligned", lambda s: s["zl"] if s["zl"] != "-" else None),
                    ("zl_aligned_else_template", lambda s: s["zl"] if s["zl"] != "-" else s["t"])):
        by_line = {ln: [(s["x0"], s["x1"], f(s)) for s in ss] for ln, ss in segs.items()}
        for ctoe in (False, True):
            sm = SC.summarize(S7.counts_for(by_line, wins, G, ctoe=ctoe))
            out[f"{name}{'_c_as_e' if ctoe else ''}"] = dict(one=round(sm["one"], 3), type_acc=sm["type_acc"],
                                                             type_n=sm["type_n"],
                                                             right_glyph_right_box=round(sm["one"] * (sm["type_acc"] or 0), 3))
    ev = json.loads((L.RES / "gold_eval.json").read_text())["methods"]
    out["right_glyph_right_box_prereg_types"] = {m: dict(c_as_c=round(v["one"] * (v["type_acc"] or 0), 3),
                                                         c_as_e=round(v["one"] * (v["type_acc_c_as_e"] or 0), 3))
                                                 for m, v in ev.items()}
    L.dump(L.RES / "exploratory.json", dict(note="exploratory, after the preregistered scoring; not a claim", **out),
           indent=1)
    L.log("1171_exploratory", json.dumps(out))


if __name__ == "__main__":
    main()
