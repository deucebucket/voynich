"""Round 113 step 7: score the blind by-eye passes (A2, S1, U3) against each other and against the pipeline.

python3 scripts113/1137_score_eye.py a2|s1|u3
Inputs: results113/eye_<w>_key.json (pipeline labels, never shown to the passes) and results113/eye_<w>_pass{A,B}.json,
optional results113/eye_<w>_passC.json (third blind pass on the A/B disagreements only).
Pass file: {"items": {"<num>": <answer>}} with answer a label (a2), {"outline":..,"type":..} (s1) or
{"paint_removed":..,"ink_crisp":..,"invented":..} (u3).
Adjudicated label: A when A == B, else C when C exists, else unresolved (left out of accuracy, counted).
Output: results113/eye_<w>_score.json (+ eye_s1_adjudicated.json for the Symbol Lab provenance).
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib113 as L  # noqa: E402
import numpy as np  # noqa: E402

PAINTS = {"paint:green", "paint:blue", "paint:red_brown", "paint:yellow_ochre", "paint:other"}


def kappa(a, b):
    labs = sorted(set(a) | set(b))
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[l] * cb[l] for l in labs) / (n * n)
    return round((po - pe) / (1 - pe), 4) if pe < 1 else 1.0


def load(w, p):
    f = L.RES / f"eye_{w}_pass{p}.json"
    return {int(k): v for k, v in json.loads(f.read_text())["items"].items()} if f.exists() else None


def adjud(A, B, C, nums, get=lambda v: v):
    out = {}
    for n in nums:
        a, b = get(A.get(n)), get(B.get(n))
        if a is not None and a == b:
            out[n] = a
        elif C and get(C.get(n)) is not None:
            out[n] = get(C.get(n))
        else:
            out[n] = None
    return out


def wilson(k, n):
    if n == 0:
        return None
    z = 1.96
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - h) / d, 4), round((c + h) / d, 4)]


def a2():
    key = {r["num"]: r for r in json.loads((L.RES / "eye_a2_key.json").read_text())["items"]}
    A, B, C = load("a2", "A"), load("a2", "B"), load("a2", "C")
    nums = sorted(key)
    both = [n for n in nums if n in A and n in B]
    k_full = kappa([A[n] for n in both], [B[n] for n in both])
    grp = lambda v: "paint" if v in PAINTS else v  # noqa: E731
    k_grp = kappa([grp(A[n]) for n in both], [grp(B[n]) for n in both])
    adj = adjud(A, B, C, nums)
    rows, ok, n_eval = [], 0, 0
    for n in nums:
        t = adj[n]
        pipe = key[n]["pipeline"]
        evalable = t is not None and t != "cant_tell"
        hit = evalable and (t == pipe)
        if evalable:
            n_eval += 1
            ok += hit
        rows.append(dict(num=n, page=key[n]["page"], pipeline=pipe, conf=key[n]["conf"], A=A.get(n), B=B.get(n), C=(C or {}).get(n), adjudicated=t, correct=hit if evalable else None))
    conf = Counter((r["pipeline"], r["adjudicated"]) for r in rows if r["correct"] is not None)
    per_class = {}
    for c in sorted({r["pipeline"] for r in rows}):
        rr = [r for r in rows if r["pipeline"] == c and r["correct"] is not None]
        per_class[c] = dict(n=len(rr), acc=round(sum(r["correct"] for r in rr) / len(rr), 3) if rr else None)
    acc = ok / n_eval if n_eval else None
    out = dict(n=len(nums), n_evaluable=n_eval, n_unresolved=sum(adj[n] is None for n in nums),
               n_cant_tell=sum(adj[n] == "cant_tell" for n in nums), accuracy=round(acc, 4) if acc is not None else None,
               accuracy_ci95=wilson(ok, n_eval), kappa_AB=k_full, kappa_AB_paint_grouped=k_grp,
               per_pipeline_class=per_class, confusion=[[p, t, c] for (p, t), c in conf.most_common()],
               A2_pass=bool(acc is not None and acc >= 0.85 and k_full is not None and k_full >= 0.6), rows=rows)
    L.atomic_json(out, L.RES / "eye_a2_score.json")
    print(json.dumps({k: v for k, v in out.items() if k not in ("rows",)}, indent=1))


def s1():
    key = {r["num"]: r for r in json.loads((L.RES / "eye_s1_key.json").read_text())["items"]}
    A, B, C = load("s1", "A"), load("s1", "B"), load("s1", "C")
    nums = sorted(key)
    both = [n for n in nums if n in A and n in B]
    ko = kappa([A[n]["outline"] for n in both], [B[n]["outline"] for n in both])
    kt = kappa([A[n]["type"] for n in both], [B[n]["type"] for n in both])
    ao = adjud(A, B, C, nums, lambda v: v and v.get("outline"))
    at = adjud(A, B, C, nums, lambda v: v and v.get("type"))
    rows = []
    for n in nums:
        k = key[n]
        rows.append(dict(num=n, id=k["id"], stratum=k["stratum"], pipeline_type=k["pipeline_type"], conf=k["conf"],
                         outline=ao[n], type=at[n], A=A.get(n), B=B.get(n), C=(C or {}).get(n)))
    res = [r for r in rows if r["outline"] is not None]
    good = sum(r["outline"] == "good" for r in res)
    hi = [r for r in rows if r["conf"] >= 0.6 and r["type"] not in (None, "cant_tell") and r["outline"] != "not_an_object"]
    tacc = sum(r["type"] == r["pipeline_type"] for r in hi)
    by_str = {}
    for s in ("data56_matched", "new", "low_conf"):
        rr = [r for r in res if r["stratum"] == s]
        by_str[s] = dict(n=len(rr), outline=dict(Counter(r["outline"] for r in rr)))
    out = dict(n=len(nums), outline_counts=dict(Counter(r["outline"] for r in res)), good_share=round(good / len(res), 4) if res else None,
               good_ci95=wilson(good, len(res)), type_acc_high_conf=round(tacc / len(hi), 4) if hi else None, n_high_conf=len(hi),
               type_acc_ci95=wilson(tacc, len(hi)), kappa_outline=ko, kappa_type=kt, by_stratum=by_str,
               type_confusion=[[p, t, c] for (p, t), c in Counter((r["pipeline_type"], r["type"]) for r in hi).most_common()],
               rows=rows)
    out["S1_pass"] = bool(out["good_share"] is not None and out["good_share"] >= 0.7 and out["type_acc_high_conf"] is not None
                          and out["type_acc_high_conf"] >= 0.75 and (ko or 0) >= 0.6 and (kt or 0) >= 0.6)
    L.atomic_json(out, L.RES / "eye_s1_score.json")
    L.atomic_json(dict(items=[dict(id=r["id"], outline=r["outline"], type=r["type"]) for r in rows]), L.RES / "eye_s1_adjudicated.json")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


def u3():
    key = {r["num"]: r for r in json.loads((L.RES / "eye_u3_key.json").read_text())["items"]}
    A, B, C = load("u3", "A"), load("u3", "B"), load("u3", "C")
    nums = sorted(key)
    out = dict(n=len(nums))
    for f in ("paint_removed", "ink_crisp", "invented"):
        both = [n for n in nums if n in A and n in B]
        out[f"kappa_{f}"] = kappa([A[n][f] for n in both], [B[n][f] for n in both])
        adj = adjud(A, B, C, nums, lambda v, f=f: v and v.get(f))
        out[f] = dict(Counter(v for v in adj.values()))
    adj_pr = adjud(A, B, C, nums, lambda v: v and v.get("paint_removed"))
    adj_ic = adjud(A, B, C, nums, lambda v: v and v.get("ink_crisp"))
    adj_inv = adjud(A, B, C, nums, lambda v: v and v.get("invented"))
    okc = [n for n in nums if adj_pr[n] in ("yes", "mostly") and adj_ic[n] in ("yes", "mostly")]
    res = [n for n in nums if adj_pr[n] is not None and adj_ic[n] is not None]
    inv = [n for n in nums if adj_inv[n] == "yes"]
    resi = [n for n in nums if adj_inv[n] is not None]
    out.update(both_ok_share=round(len(okc) / len(res), 4) if res else None, both_ok_ci95=wilson(len(okc), len(res)),
               invented_share=round(len(inv) / len(resi), 4) if resi else None, invented_ci95=wilson(len(inv), len(resi)),
               rows=[dict(num=n, page=key[n]["page"], A=A.get(n), B=B.get(n), C=(C or {}).get(n)) for n in nums])
    out["U3_pass"] = bool(out["both_ok_share"] is not None and out["both_ok_share"] >= 0.8 and out["invented_share"] is not None
                          and out["invented_share"] <= 0.05)
    L.atomic_json(out, L.RES / "eye_u3_score.json")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    dict(a2=a2, s1=s1, u3=u3)[sys.argv[1]]()
