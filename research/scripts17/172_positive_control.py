#!/usr/bin/env python3
"""Stage 2: positive controls, run BEFORE the real endpoints are scored.

Hosts are real, mapped, non-paragraph-initial lines whose first word has no gallows.  A synthetic
stem + overline is painted from the start of the first word (gallows17/synth.py) and the crop is
measured by the same code as the real data.  Sets:
    aligned   the stroke ends inside the next word's first glyph         -> the span test must fire
    random    stroke lengths drawn from the real length distribution      -> it must not
    core      the stroke ends exactly at a word's core/ending boundary    -> glyph-unit span recovery
    cross     the stroke passes through the ascender of a later gallows    -> crossing classifier recall
    above     (top lines) the stroke runs clear above everything           -> crossing false alarms
Also: how often the word-order check accepts a line paired with the WRONG transcription line.
Writes results17/positive_control.json."""
import sys, json, pathlib, collections, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from gallows17 import config as C, pagegeom as G, measure as M, synth as SY, stats as S, scope as SC, words as W

PT = None
HOSTS = None
REAL_L = None
ALL = None


def init(hosts, real_l, allrecs):
    global PT, HOSTS, REAL_L, ALL
    PT, HOSTS, REAL_L, ALL = G.page_table(), hosts, real_l, allrecs


def crop_of(dark, r):
    g = r["geo"]
    return dark[int(g["r0"]):int(g["r1"]), int(g["c0"]):int(g["c1"])].copy(), g


def one(dark, r, kind_set, rng, regime):
    crop, g = crop_of(dark, r)
    p, cy = g["p"], g["cy"]
    if regime == "free":                                       # emulate a first line: erase everything above this line
        crop[:int(cy - 0.72 * p)] = 0
        g = dict(g, top=True)
    x_start = r["blobs"][0][0] - 2
    h = rng.uniform(0.45, 1.3) if g["top"] else rng.uniform(0.45, 0.9)
    form = ["line", "loop", "hook"][int(rng.integers(0, 3))]
    exp = {}
    if kind_set == "aligned":
        x_end = rng.uniform(r["g2"][0], r["g2"][1])
    elif kind_set == "random":
        x_end = min(x_start + float(rng.choice(REAL_L)) * p, max(r["geo"]["x1"], r["blobs"][-1][1]) - 5)
    elif kind_set == "core":
        opts = [(wi, SC.ending_len(us)) for wi, us in enumerate(r["units"][:min(2, r["n_valid"])]) if SC.ending_len(us)]
        if not opts:
            return None
        wi, n = opts[int(rng.integers(0, len(opts)))]
        x_end = r["glyphs"][wi][len(r["units"][wi]) - n][0] - 1
        exp["span_end"] = sum(len(u) for u in r["units"][:wi]) + len(r["units"][wi]) - n
        form = "line"
    elif kind_set in ("cross", "above"):
        tg = [(wi, gi) for wi, us in enumerate(r["units"][:r["n_valid"]]) for gi, u in enumerate(us)
              if wi >= 1 and u in ("p", "t", "k", "f")]
        if not tg or (kind_set == "above" and not g["top"]):
            return None
        wi, gi = tg[0]
        xa, xb = r["glyphs"][wi][gi]
        x_end = xb + 0.35 * p
        h = 0.50 if kind_set == "cross" else 1.25
        exp["target"] = [wi, gi]
        form = "line"
    if x_end - x_start < 0.3 * p:
        return None
    img, truth = SY.paint(crop, g, x_start, x_end, h, rng, kind=form, slope_deg=0.0 if kind_set in ("cross", "above") else None)
    rec, _ = M.measure(img, g, r["units"], window=(x_start - 0.3 * p, x_start + 0.3 * p))
    out = dict(set=kind_set, regime=regime, line_id=r["line_id"], form=form, h=float(h), top=g["top"], true_end=truth["x_end"],
               found=bool(rec["stroke"] is not None and rec["seg_ok"] and "g2" in rec), tone=truth["tone"])
    if not out["found"]:
        return out
    st = rec["stroke"]
    out.update(err=float(st["xr"] - truth["x_end"]), clipped=st["clipped"], end_form=st["end_form"],
               rec={k: rec[k] for k in ("seg_ok", "n_valid", "g2", "blobs", "glyphs", "p")} | dict(stroke=dict(leg=st["leg"], xr=st["xr"]), geo=dict(x1=g["x1"])))
    if "span_end" in exp:
        flat = SC.flatten(dict(units=r["units"], glyphs=rec["glyphs"]))
        out["span_end"], out["span_true"] = SC.span_end(flat, st["xr"]), exp["span_end"]
    if "target" in exp:
        wi, gi = exp["target"]
        if wi < len(rec.get("cross", [])) and gi < len(rec["cross"][wi]):
            out["cls"] = rec["cross"][wi][gi]["cls"]
            out["where"] = rec["cross"][wi][gi].get("where")
    return out


def job(page):
    dark, _, _ = G.darkness_full(page, PT[page])
    out = []
    for r in HOSTS.get(page, []):
        rng = np.random.default_rng([C.SEED, stable_hash(r["line_id"])])
        for regime in ("free", "busy"):
            for ks in ("aligned", "random", "core", "cross", "above"):
                o = one(dark, r, ks, rng, regime)
                if o:
                    out.append(o)
    # mapping control: pair each paragraph-start line with the transcription of another line
    wrong = []
    rng = np.random.default_rng([C.SEED, 7, len(page)])
    for r in ALL.get(page, []):
        other = ALL["_pool"][int(rng.integers(0, len(ALL["_pool"])))]
        if other["line_id"] == r["line_id"]:
            continue
        crop, g = crop_of(dark, r)
        rec, _ = M.measure(crop, g, other["units"])
        wrong.append(rec["tier"])
    return out, wrong


def stable_hash(s):
    return sum((i + 1) * ord(c) for i, c in enumerate(s))


def main():
    recs = json.loads((C.RESULTS / "measure.json").read_text())["records"]
    real_l = [(r["stroke"]["xr"] - r["stroke"]["leg"]) / r["p"] for r in recs
              if r["pi"] and r.get("stroke") and r["stroke"]["noise"] <= C.MAX_NOISE]
    real_l = [x for x in real_l if x >= 0.3]
    hosts = collections.defaultdict(list)
    for r in recs:
        if (not r["pi"]) and r["tier"] == "count" and r["n_valid"] >= 2 and "g2" in r and r["gallows_i"] is None and r["n_drawing_breaks"] == 0:
            hosts[r["page"]].append(r)
    allrecs = collections.defaultdict(list)
    for r in recs:
        if r["pi"]:
            allrecs[r["page"]].append(r)
    allrecs["_pool"] = [dict(line_id=r["line_id"], units=r["units"]) for r in recs]
    pages = sorted(set(hosts) | (set(allrecs) - {"_pool"}))
    with mp.Pool(C.N_WORKERS, initializer=init, initargs=(dict(hosts), real_l, dict(allrecs))) as pool:
        res = pool.map(job, pages, chunksize=1)
    trials = [t for o, _ in res for t in o]
    wrong = [w for _, ws in res for w in ws]
    out = dict(n_hosts=sum(len(v) for v in hosts.values()), n_trials=len(trials))
    out["free"], out["busy"] = {}, {}
    for regime, ks in [(rg, k) for rg in ("free", "busy") for k in ("aligned", "random", "core", "cross", "above")]:
        T = [t for t in trials if t["set"] == ks and t["regime"] == regime]
        F = [t for t in T if t["found"]]
        err = np.array([t["err"] for t in F])
        d = dict(n=len(T), found=len(F), found_share=len(F) / max(1, len(T)))
        if len(F):
            d.update(median_abs_err_px=float(np.median(np.abs(err))), within_tol=float((np.abs(err) <= C.TOL_PX).mean()),
                     within_2tol=float((np.abs(err) <= 2 * C.TOL_PX).mean()), bias_px=float(np.median(err)))
            for fm in ("line", "loop", "hook"):
                e = np.array([t["err"] for t in F if t["form"] == fm])
                if len(e):
                    d["form_" + fm] = dict(found=int(len(e)), within_tol=float((np.abs(e) <= C.TOL_PX).mean()),
                                           end_forms=dict(collections.Counter(t["end_form"] for t in F if t["form"] == fm)))
        if ks in ("aligned", "random") and len(F) >= 10:
            V = [S.view(t["rec"]) for t in F]
            d["span_test_all"] = S.summarise(V, n=2000)
            d["span_test_all"]["verdict"] = S.verdict(d["span_test_all"])
            rng = np.random.default_rng(C.SEED)
            sub = [V[i] for i in rng.choice(len(V), min(len(V), 60), replace=False)]
            d["span_test_n60"] = S.summarise(sub, n=2000)
            d["span_test_n60"]["verdict"] = S.verdict(d["span_test_n60"])
        if ks == "core" and F:
            d["span_end_exact"] = float(np.mean([t["span_end"] == t["span_true"] for t in F]))
            d["span_end_within1"] = float(np.mean([abs(t["span_end"] - t["span_true"]) <= 1 for t in F]))
        if ks in ("cross", "above") and F:
            d["classes"] = dict(collections.Counter(t.get("cls", "not classified") for t in F))
            d["crossed_share"] = float(np.mean([t.get("cls") == "crossed" for t in F]))
            d["where"] = dict(collections.Counter(str(t.get("where")) for t in F if t.get("cls") == "crossed"))
        out[regime][ks] = d
    out["mapping_control"] = dict(n=len(wrong), wrong_line_accepted_count_tier=float(np.mean([w == "count" for w in wrong])), wrong_line_accepted_prefix_tier=float(np.mean([w == "prefix" for w in wrong])),
                                  note="share of paragraph-start crops whose word-order check passes with a random other line's words")
    crit = json.loads((C.RESULTS / "criteria.json").read_text())["positive_control"]
    out["verdicts"] = dict(criteria=crit)
    for regime in ("free", "busy"):
        o = out[regime]
        a = o["aligned"]
        out["verdicts"][regime] = dict(
            endpoint="PASS" if a["found_share"] >= 0.8 and a.get("within_tol", 0) >= 0.8 else "FAIL",
            span_test="PASS" if (a.get("span_test_n60", {}).get("verdict") == "PASS" and o["random"].get("span_test_n60", {}).get("p_b", 0) > 0.05) else "FAIL",
            core="PASS" if o["core"].get("span_end_exact", 0) >= 0.7 else "FAIL",
            crossing="PASS" if (o["cross"].get("crossed_share", 0) >= 0.7 and o["above"].get("crossed_share", 1) <= 0.1) else "FAIL")
    for t in trials:
        t.pop("rec", None)
    out["trials"] = trials
    (C.RESULTS / "positive_control.json").write_text(json.dumps(out))
    for regime in ("free", "busy"):
        for ks, d in out[regime].items():
            print(regime, ks, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items() if not isinstance(v, dict)})
            for k in ("span_test_n60", "classes", "where"):
                if k in d:
                    print("    ", k, d[k])
    print(out["mapping_control"], out["verdicts"]["free"], out["verdicts"]["busy"])


if __name__ == "__main__":
    main()
