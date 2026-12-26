#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 160c (Proposal Q, arm 2): R28 repair, flat-bar vs hooked p/f gallows from blinded eye labels.
Prereg: scripts160c/PREREG160C_R28_EYE_LABELS.md (locked 2026-11-26, before any eye label existed).

Pipeline order follows the preregistration: (1) data gate, (2) controls on the real metadata with
simulated labels, (3) the H1-H6 tests on the certified labels. The label associations in the real
data are not examined until the controls have run.

Labels are read from the workshop store (var/workshop.db, collection 'r28_label') and the queue
manifest (library/manuscripts/voynich/r28/manifest.json), replicating the agent-token /r28/export
row for row: manifest meta + blind_id + page + box_px + labels {rater.pN}. Duplicate label records
for one (rater, pass, blind_id) resolve last-write-wins in record-id order, as in routes_r28.rs
all_labels(). The replicated export is written to results160c/labels_export_160c.jsonl.

Analysis variables come from the Round 112 glyph instances (data112/glyph_instances.jsonl.gz),
joined on the instance id: hand, section, word_pos (H2), the next unit in line order (H5).
H1's paragraph-first-line flag is the corpus 'pi' flag of the instance's line
(data10/corpora10b.json, voynich_running, first token of the line, as in scripts158).
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import collections, gzip, json, math, pathlib, sqlite3, sys
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
MAIN = main_root()
OUT = BASE / "results160c"; OUT.mkdir(exist_ok=True)
SEED = 160300
NPERM = 10_000          # preregistered for the tests
NPERM_CTRL = NPERM      # controls use the same 10,000 permutations (prereg fixes 30 seeds;
                        # the permutation count for controls is unspecified, so the test value is used)
CTRL_SEEDS = 30
CLASSES = ["bar", "hook", "loop", "none", "unclear", "not-pf"]
RATER = "owner"

# ---------------------------------------------------------------- data load
mf = json.loads((MAIN / "library/manuscripts/voynich/r28/manifest.json").read_text())
items = {it["blind_id"]: it for it in mf["items"]}
assert len(items) == 400, len(items)

db = sqlite3.connect(f"file:{MAIN / 'var/workshop.db'}?mode=ro", uri=True)
labels = collections.defaultdict(dict)   # (rater, pass) -> {blind_id: label}, last write wins
n_rec = 0
for rid, body, deleted in db.execute(
        "SELECT id, body, deleted FROM records WHERE collection='r28_label' ORDER BY id"):
    if deleted:
        continue
    d = json.loads(body)
    labels[(d["rater"], int(d["pass"]))][d["blind_id"]] = d["label"]
    n_rec += 1

export_rows = []
for bid, it in items.items():
    lab = {}
    for (rater, p), m in sorted(labels.items()):
        if bid in m:
            lab[f"{rater}.p{p}"] = m[bid]
    row = {k: v for k, v in it.items() if k not in ("blind_id", "page", "box_px")}
    row.update({"blind_id": bid, "page": it["page"], "box_px": it["box_px"], "labels": lab})
    export_rows.append(row)
with open(OUT / "labels_export_160c.jsonl", "w") as f:
    for r in export_rows:
        f.write(json.dumps(r) + "\n")

p1, p2 = labels[(RATER, 1)], labels[(RATER, 2)]
raters = sorted({r for (r, _) in labels})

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

# ---------------------------------------------------------------- data gate
both = sorted(set(p1) & set(p2))
gate = {
    "records_read": n_rec, "raters": raters,
    "pass1_labelled": len(p1), "pass2_labelled": len(p2), "both_passes": len(both),
    "coverage_min_frac": min(len(p1), len(p2)) / 400,
}
conf = collections.Counter((p1[b], p2[b]) for b in both)
agree = sum(v for (a, b), v in conf.items() if a == b)
po = agree / len(both)
m1 = collections.Counter(p1[b] for b in both); m2 = collections.Counter(p2[b] for b in both)
pe = sum(m1[c] * m2[c] for c in CLASSES) / len(both) ** 2
kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
gate.update({"agreement": agree, "po": po, "pe": pe, "kappa": kappa,
             "confusion": {f"{a}|{b}": v for (a, b), v in sorted(conf.items())},
             "pass1_dist": dict(m1), "pass2_dist": dict(m2)})
gate["coverage_ok"] = len(p1) >= 360 and len(p2) >= 360
gate["kappa_ok"] = kappa >= 0.60
gate["met"] = bool(gate["coverage_ok"] and gate["kappa_ok"])
print(json.dumps({"gate": gate}, indent=1))

# certified labels: pass-1 label where the passes agree; unclear / not-pf excluded.
cert = {}
excl = collections.Counter()
for b in both:
    if p1[b] != p2[b]:
        excl["disagreement"] += 1
    elif p1[b] in ("unclear", "not-pf"):
        excl[f"agreed_{p1[b]}"] += 1
    elif p1[b] == "bar":
        cert[b] = "BAR"
    elif p1[b] in ("hook", "loop"):
        cert[b] = "HOOK"
    else:
        excl[f"agreed_{p1[b]}_not_in_analysis_classes"] += 1
print("certified BAR/HOOK:", len(cert), collections.Counter(cert.values()), "excluded:", dict(excl))

# analysis frame
rows, join_warn = [], 0
for bid, lab in sorted(cert.items()):
    it = items[bid]
    d = inst.get(it["instance"])
    if d is None or d["word"] != it["word"]:
        join_warn += 1
        continue
    nxt = by_line_k.get((d["line"], d["k"] + 1))
    rows.append({
        "blind_id": bid, "y": 1 if lab == "HOOK" else 0, "hand": str(d["hand"]),
        "section": d["section"], "para_first": line_pi[d["line"]],
        "word_initial": d["word_pos"] == 0,
        "next_class": next_class(nxt["eva"]) if nxt else None,
        "letter": it["unit"],
    })
print("analysis rows:", len(rows), "join warnings:", join_warn)

# ---------------------------------------------------------------- test machinery
def g_stat(counts):
    """G (log-likelihood ratio) for a 2 x C table given as HOOK counts and totals per category."""
    counts = np.asarray(counts, dtype=float)
    tot = counts.sum(axis=0)
    colsum = counts.sum(axis=1, keepdims=True)
    n = tot.sum()
    if n == 0 or colsum.min() == 0:
        return 0.0
    exp = colsum * tot / n
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where(counts > 0, counts * np.log(counts / exp), 0.0)
    return float(2 * terms.sum())

def run_test(y, cats, strata, rng, nperm):
    """Permutation G-test: labels shuffled within strata cells. Returns observed G,
    null mean/sd, z, empirical p, per-category HOOK shares."""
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
    pc = np.stack([ (1 - perm) @ onehot, perm @ onehot ])  # 2 x nperm x C
    tot = pc.sum(axis=0, keepdims=True)                    # category totals (1 x P x C)
    colsum = pc.sum(axis=2, keepdims=True)                 # label totals (2 x P x 1)
    exp = colsum * tot / pc.sum(axis=(0, 2), keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where(pc > 0, pc * np.log(pc / exp), 0.0)
    null = 2 * terms.sum(axis=(0, 2))
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    shares = {c: (float(obs_counts[1, i] / obs_counts[:, i].sum()) if obs_counts[:, i].sum() else None)
              for i, c in enumerate(ucats)}
    ns = {c: int(obs_counts[:, i].sum()) for i, c in enumerate(ucats)}
    return {"G": obs, "null_mean": mu, "null_sd": sd,
            "z": (obs - mu) / sd if sd > 0 else None,
            "p": float((1 + np.sum(null >= obs)) / (1 + nperm)),
            "hook_share": shares, "n": ns}

def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out = [0.0] * len(ps); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = run
    return out

def all_tests(rows, y, rng, nperm):
    y = np.asarray(y)
    hs = np.array([f"{r['hand']}|{r['section']}" for r in rows])
    tests = {}
    tests["H1_position"] = run_test(y, [r["para_first"] for r in rows], hs, rng, nperm)
    tests["H2_word_position"] = run_test(y, [r["word_initial"] for r in rows], hs, rng, nperm)
    hand_n = collections.Counter(r["hand"] for r in rows)
    keep = [i for i, r in enumerate(rows) if hand_n[r["hand"]] >= 10]
    tests["H3_hand"] = run_test(y[keep], [rows[i]["hand"] for i in keep],
                                [rows[i]["section"] for i in keep], rng, nperm)
    sec_n = collections.Counter(r["section"] for r in rows)
    keep = [i for i, r in enumerate(rows) if sec_n[r["section"]] >= 10]
    tests["H4_section"] = run_test(y[keep], [rows[i]["section"] for i in keep],
                                   [rows[i]["hand"] for i in keep], rng, nperm)
    keep = [i for i, r in enumerate(rows) if r["next_class"] is not None]
    tests["H5_context"] = run_test(y[keep], [rows[i]["next_class"] for i in keep],
                                   [f"{rows[i]['hand']}|{rows[i]['section']}" for i in keep], rng, nperm)
    tests["H6_letter"] = run_test(y, [r["letter"] for r in rows], hs, rng, nperm)
    adj = holm([t["p"] for t in tests.values()])
    for t, a in zip(tests.values(), adj):
        t["p_holm"] = a
        sh = [v for v in t["hook_share"].values() if v is not None]
        t["ratio_max_min_share"] = (max(sh) / min(sh)) if len(sh) > 1 and min(sh) > 0 else None
    return tests

# ---------------------------------------------------------------- controls (simulated labels)
y_real = np.array([r["y"] for r in rows])
ctrl = {"n_certified": len(rows), "seeds": CTRL_SEEDS, "perms_per_seed": NPERM_CTRL,
        "pc_assoc": {}, "nc_null": {}}
if gate["met"]:
    pc_calls = collections.Counter(); nc_calls = collections.Counter(); nc_any = 0
    for s in range(CTRL_SEEDS):
        rng = np.random.default_rng(np.random.SeedSequence([SEED, 1000 + s]))
        base = rng.random(len(rows))
        y_pc = (base < np.where([r["para_first"] for r in rows], 0.55, 0.30)).astype(int)
        t = all_tests(rows, y_pc, rng, NPERM_CTRL)
        for name, tt in t.items():
            if tt["p_holm"] < 0.05:
                pc_calls[name] += 1
        rng = np.random.default_rng(np.random.SeedSequence([SEED, 2000 + s]))
        y_nc = (rng.random(len(rows)) < 0.30).astype(int)
        t = all_tests(rows, y_nc, rng, NPERM_CTRL)
        any_call = False
        for name, tt in t.items():
            if tt["p_holm"] < 0.05:
                nc_calls[name] += 1; any_call = True
        nc_any += any_call
    ctrl["pc_assoc"] = {"calls": dict(pc_calls),
                        "H1_call_rate": pc_calls["H1_position"] / CTRL_SEEDS}
    ctrl["nc_null"] = {"calls": dict(nc_calls),
                       "per_test_call_rate": {k: v / CTRL_SEEDS for k, v in nc_calls.items()},
                       "any_call_rate": nc_any / CTRL_SEEDS}
    ctrl["pc_pass"] = ctrl["pc_assoc"]["H1_call_rate"] >= 0.80
    ctrl["nc_pass"] = all(v / CTRL_SEEDS <= 0.10 for v in nc_calls.values())
    ctrl["pass"] = bool(ctrl["pc_pass"] and ctrl["nc_pass"])
    print(json.dumps({"controls": ctrl}, indent=1))
(OUT / "controls_160c.json").write_text(json.dumps(ctrl, indent=1))

# ---------------------------------------------------------------- real tests
result = {"gate": gate, "certified": {"n": len(cert),
          "dist": dict(collections.Counter(cert.values())), "excluded": dict(excl)},
          "analysis_rows": len(rows), "controls": ctrl}
if not gate["met"]:
    result["verdict"] = "DEFERRED_AWAITING_LABELS"
elif not ctrl.get("pass"):
    result["verdict"] = "UNTESTABLE_INSTRUMENT"
else:
    rng = np.random.default_rng(np.random.SeedSequence([SEED]))
    tests = all_tests(rows, y_real, rng, NPERM)
    result["tests"] = tests
    sig = [name for name, t in tests.items() if t["p_holm"] < 0.05]
    result["significant"] = sig
    result["verdict"] = "CERTIFIED_SIGNAL" if sig else "CERTIFIED_NULL"
print(json.dumps({"verdict": result["verdict"],
                  "significant": result.get("significant")}, indent=1))
(OUT / "eval_160c.json").write_text(json.dumps(result, indent=1))
