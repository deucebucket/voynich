#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 160c under Wave 6 Proposal AB: do eye-labelled BAR vs HOOK p/f gallows diverge
distributionally, within pages and across pages?
Prereg: scripts160c/PREREG160C_AB_VARIANT.md (locked before this battery ran).
Data: the certified labels banked by the PREREG160C run (results160c/labels_export_160c.jsonl),
Round 112 glyph instances for variables, corpus 'pi' for paragraph-first lines.
Controls (30-seed own-shuffle) are written before the real battery is computed.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import collections, gzip, json, pathlib
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
MAIN = main_root()
OUT = BASE / "results160c_ab"; OUT.mkdir(exist_ok=True)
SEED = 160400
NPERM = 10_000
CTRL_SEEDS, CTRL_PERM = 30, 2_000

# ---------------------------------------------------------------- data
export = [json.loads(l) for l in open(BASE / "results160c/labels_export_160c.jsonl")]
inst = {}
with gzip.open(BASE / "data112/glyph_instances.jsonl.gz", "rt") as f:
    for line in f:
        d = json.loads(line)
        inst[d["id"]] = d
by_line_k = {(d["line"], d["k"]): d for d in inst.values()}
corp = json.loads((MAIN / "data10/corpora10b.json").read_text())["corpora"]["voynich_running"]["tokens"]
line_pi = {}
for t in corp:
    line_pi.setdefault(t["ln"], bool(t["pi"]))

def next_class(eva):
    if eva in ("ch", "sh"):
        return "ch/sh"
    if eva and set(eva) == {"e"}:
        return "e"
    if eva in ("o", "a", "y"):
        return eva
    return "other"

rows = []
for r in export:
    lab = r["labels"].get("owner.p1")
    if lab is None or lab != r["labels"].get("owner.p2") or lab not in ("bar", "hook", "loop"):
        continue
    d = inst[r["instance"]]
    nxt = by_line_k.get((d["line"], d["k"] + 1))
    rows.append({"y": 1 if lab in ("hook", "loop") else 0, "page": r["page"],
                 "hand": str(d["hand"]), "section": d["section"], "currier": d["currier"],
                 "para_first": line_pi[d["line"]], "word_initial": d["word_pos"] == 0,
                 "next_class": next_class(nxt["eva"]) if nxt else None, "letter": r["unit"]})
print("certified rows:", len(rows), collections.Counter(r["y"] for r in rows))

# ---------------------------------------------------------------- machinery (same as 1601)
def g_stat(counts):
    counts = np.asarray(counts, dtype=float)
    tot = counts.sum(axis=0); colsum = counts.sum(axis=1, keepdims=True); n = tot.sum()
    if n == 0 or colsum.min() == 0:
        return 0.0
    exp = colsum * tot / n
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where(counts > 0, counts * np.log(counts / exp), 0.0)
    return float(2 * terms.sum())

def run_test(y, cats, strata, rng, nperm):
    cats = np.asarray(cats)
    ucats = [c for c in dict.fromkeys(cats.tolist())]
    ci = np.array([ucats.index(c) for c in cats])
    onehot = np.zeros((len(y), len(ucats))); onehot[np.arange(len(y)), ci] = 1.0
    obs_counts = np.stack([onehot[y == 0].sum(axis=0), onehot[y == 1].sum(axis=0)])
    obs = g_stat(obs_counts)
    strata = np.asarray(strata)
    perm = np.tile(y.astype(float), (nperm, 1))
    for s in dict.fromkeys(strata.tolist()):
        idx = np.where(strata == s)[0]
        if len(idx) < 2:
            continue
        order = np.argsort(rng.random((nperm, len(idx))), axis=1)
        perm[:, idx] = y[idx][order]
    pc = np.stack([(1 - perm) @ onehot, perm @ onehot])
    tot = pc.sum(axis=0, keepdims=True); colsum = pc.sum(axis=2, keepdims=True)
    exp = colsum * tot / pc.sum(axis=(0, 2), keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where(pc > 0, pc * np.log(pc / exp), 0.0)
    null = 2 * terms.sum(axis=(0, 2))
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    shares = {str(c): (float(obs_counts[1, i] / obs_counts[:, i].sum()) if obs_counts[:, i].sum() else None)
              for i, c in enumerate(ucats)}
    ns = {str(c): int(obs_counts[:, i].sum()) for i, c in enumerate(ucats)}
    return {"G": obs, "null_mean": mu, "null_sd": sd, "z": (obs - mu) / sd if sd > 0 else None,
            "p": float((1 + np.sum(null >= obs)) / (1 + nperm)), "hook_share": shares, "n": ns}

def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out = [0.0] * len(ps); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = run
    return out

def battery(rows, y, rng, nperm):
    y = np.asarray(y)
    hs = np.array([f"{r['hand']}|{r['section']}" for r in rows])
    t = {}
    pg_n = collections.Counter(r["page"] for r in rows)
    keep = [i for i, r in enumerate(rows) if pg_n[r["page"]] >= 10]
    t["T1_page"] = run_test(y[keep], [rows[i]["page"] for i in keep], hs[keep], rng, nperm)
    hd_n = collections.Counter(r["hand"] for r in rows)
    keep = [i for i, r in enumerate(rows) if hd_n[r["hand"]] >= 10]
    t["T2_hand"] = run_test(y[keep], [rows[i]["hand"] for i in keep],
                            [rows[i]["section"] for i in keep], rng, nperm)
    se_n = collections.Counter(r["section"] for r in rows)
    keep = [i for i, r in enumerate(rows) if se_n[r["section"]] >= 10]
    t["T3_section"] = run_test(y[keep], [rows[i]["section"] for i in keep],
                               [rows[i]["hand"] for i in keep], rng, nperm)
    t["T4_currier"] = run_test(y, [r["currier"] for r in rows], hs, rng, nperm)
    t["T5_paragraph_first"] = run_test(y, [r["para_first"] for r in rows], hs, rng, nperm)
    t["T6_word_initial"] = run_test(y, [r["word_initial"] for r in rows], hs, rng, nperm)
    keep = [i for i, r in enumerate(rows) if r["next_class"] is not None]
    t["T7_next_unit"] = run_test(y[keep], [rows[i]["next_class"] for i in keep], hs[keep], rng, nperm)
    t["T8_letter"] = run_test(y, [r["letter"] for r in rows], hs, rng, nperm)
    adj = holm([v["p"] for v in t.values()])
    for v, a in zip(t.values(), adj):
        v["p_holm"] = a
    return t

# ---------------------------------------------------------------- own-shuffle control
y_real = np.array([r["y"] for r in rows])
calls = collections.Counter(); any_call = 0
for s in range(CTRL_SEEDS):
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 3000 + s]))
    y_shuf = rng.permutation(y_real)
    t = battery(rows, y_shuf, rng, CTRL_PERM)
    hit = False
    for name, v in t.items():
        if v["p_holm"] < 0.01:
            calls[name] += 1; hit = True
    any_call += hit
ctrl = {"seeds": CTRL_SEEDS, "perms_per_seed": CTRL_PERM, "calls": dict(calls),
        "any_call_rate": any_call / CTRL_SEEDS,
        "valid": (any_call / CTRL_SEEDS) <= 0.10}
print(json.dumps({"control": ctrl}, indent=1))
(OUT / "controls_160c_ab.json").write_text(json.dumps(ctrl, indent=1))

# ---------------------------------------------------------------- real battery
result = {"kappa": 0.7731044769848106, "n_certified": len(rows), "control": ctrl}
if not ctrl["valid"]:
    result["verdict"] = "UNTESTABLE_INSTRUMENT"
else:
    rng = np.random.default_rng(np.random.SeedSequence([SEED]))
    tests = battery(rows, y_real, rng, NPERM)
    result["tests"] = tests
    sig = [name for name, v in tests.items() if v["p_holm"] < 0.01]
    result["significant"] = sig
    result["verdict"] = "CERTIFIED_VARIANT_SPLIT" if sig else "CERTIFIED_VARIANT_NULL"
print(json.dumps({"verdict": result["verdict"], "significant": result.get("significant")}, indent=1))
(OUT / "eval_160c_ab.json").write_text(json.dumps(result, indent=1))
