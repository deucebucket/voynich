#!/usr/bin/env python3
"""Round 78 verdict (prereg 'Decision rule'): merges the control runs, applies the gates and writes
results78/verdict.json. The first control run's paragraph-split numbers are void (label truncation bug, fixed
and rerun in controls_parasplit.json)."""
import json
import lib78 as G

R = G.RES
C = {}
for f in ("controls_lang_plant_parasplit_plant_relabel_texts.json", "controls_parasplit.json", "controls_opener.json"):
    C.update(json.load(open(R / f))["results"])
json.dump(dict(results=C, note="merged by 785; neg_parasplit from controls_parasplit.json"), open(R / "controls.json", "w"), indent=1)
T = json.load(open(R / "tests.json"))
NEG = ["neg_relabel", "neg_latin_bede", "neg_italian_dante", "neg_enc_bede", "neg_timm", "neg_shuffled_voynich"]


def ctl(name, X, feat, pos):
    for r in C.get(name, []):
        if r["X"] == X and r["feat"] == feat and r["pos"] == pos:
            return r
    return None


out = []
for r in T["primary"]:
    X, f, pos = r["X"], r["feat"], r["pos"]
    plant = ctl(f"plant_{f}", X, f, pos)
    powered = plant is not None and plant["share_sig"] >= 0.8
    negs = {n: ctl(n, X, f, pos)["share_sig"] for n in NEG if ctl(n, X, f, pos)}
    neg_ok = all(v <= 0.10 for v in negs.values())
    sig = r.get("p_holm", 1) < 0.05
    if not neg_ok:
        cls = "instrument fails negatives (not interpretable)"
    elif sig and r["D"] * G.DIRECTION[f] > 0:
        cls = "tied to layout within page" + (" (strong, D >= 0.15)" if f == "F_o" and r["D"] >= 0.15 else "")
    elif not powered:
        cls = "not detectable at this size"
    else:
        cls = "not within page"
    out.append(dict(X=X, feat=f, pos=pos, D=r["D"], pages=r["n_blocks"], p_sign=r["p_sign"], p_perm=r["p_perm"],
                    p_holm=r["p_holm"], plant_share=plant["share_sig"] if plant else None, negatives=negs, cls=cls))
B = T["B"]
nb = B["gap_locked"]["n_rings"]
op_pow = C["opener_plant"]["share_sig"] >= 0.8
b_cls = "unresolved" if nb < 15 or not op_pow else ("real start" if B["gap_locked"]["p_holm"] < 0.05 else "see report")
json.dump(dict(A=out, B=dict(n_locked=nb, opener_plant=C["opener_plant"], cls=b_cls, zl_all=B["zl_all"],
                             gap_locked=B["gap_locked"], zl_locked=B["zl_locked"], k0_share=B["k0_share"])),
          open(R / "verdict.json", "w"), indent=1, default=float)
for o in out:
    print(o["X"], o["feat"], o["pos"], "D %+.3f" % o["D"], "holm %.4f" % o["p_holm"], "plant", o["plant_share"], "->", o["cls"])
print("B", nb, "locked; opener plant", C["opener_plant"]["share_sig"], "->", b_cls)
