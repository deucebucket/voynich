"""Round 100 side output for round 102 (not gated, not preregistered here): edit costs t->p vs k->p and k->f vs t->f on the
v2 masters under the round-100 vocabulary (best of the 112 variant rules, the identity, and the fixed rules nearest to
"bend the left leg into a sweeping bar": id|drop_short, id|add_tail, and the two-step drop_short then add_tail).
-> results100/derived/pt_bentleg.json.  Shapes only."""
import json
import numpy as np
import lib100d as D

core, _ = D.L99.masters(); by = {c["name"]: c["mask"] for c in core}
sk = {n: D.skeleton(by[n]) for n in "tpkf"}
db = {n: D.TargetDB([D.pen(sk[n])]) for n in "pf"}
out = {}
for src, tgt in (("t", "p"), ("k", "p"), ("k", "f"), ("t", "f")):
    vs = D.variants(sk[src]); d = np.array([db[tgt].dist(v)[0] for v in vs])
    two = D.pen(D.modify(D.modify(sk[src], "drop_short"), "add_tail"))
    b = int(np.argmin(d))
    out["%s->%s" % (src, tgt)] = dict(identity=float(d[0]), best_rule=D.RULES[b], best=float(d[b]),
                                      id_drop_short=float(d[D.VRULES.index(("id", "drop_short"))]), id_add_tail=float(d[D.VRULES.index(("id", "add_tail"))]),
                                      drop_short_then_add_tail=float(db[tgt].dist(two)[0]),
                                      rank_of_identity=int((d < d[0]).sum()) + 1)
json.dump(dict(note="round-45 distance D (1 = typical random letter pair) after the edit; v2 masters (v3 not merged at run time); "
               "not gated, exploratory, shapes only", pairs=out), open(D.OUT / "pt_bentleg.json", "w"), indent=1)
print(json.dumps(out, indent=1))
