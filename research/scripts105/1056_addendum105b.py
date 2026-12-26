#!/usr/bin/env python3
"""Round 105b: post-results robustness addendum (Gemini third pass, Section 3, items 1-6).
Labelled POST-RESULTS: written after round 105's results were merged (PR #434).

  python3 scripts105/1056_addendum105b.py jitter   # G1 on overlapping / jittered / rotated pseudo-pages
  python3 scripts105/1056_addendum105b.py remap    # round-106 t4 offsets applied to its flagged manifest pages
  python3 scripts105/1056_addendum105b.py t1       # mapping variants, uniform start, S-or-U AUC, U share
  python3 scripts105/1056_addendum105b.py t2       # no cross-section/Currier fallback, page-only, W reported
  python3 scripts105/1056_addendum105b.py t3       # mid-line normalisation, within-page terciles, drop-out, word width
Outputs results105b/*.json; work files results105b/work/ (git-ignored).
Needs round 105's work files (scripts105/1050-1052 run first) and results105/work/junctions_u.json
(1052_align.py --voy-start uniform --only-voynich --suffix _u).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import collections
import importlib
import json
import math
import sys
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(BASE / "scripts86"))
import lib105 as X  # noqa: E402

OUT = BASE / "results105b"
WORK = OUT / "work"
R105W = X.RES / "work"
R106 = json.loads((BASE / "results106" / "t4_mapping_check.json").read_text())
R106_FLAG = {p: v["best_offset"] for p, v in R106["signature"].items() if v["flag"]}
SHIFTED4 = {"f31r", "f35r", "f49r", "f57r"}
FLAG22 = ["f13v", "f19v", "f23v", "f29v", "f30r", "f3v", "f45v", "f51r", "f52r", "f52v", "f56r", "f56v", "f6r", "f6v",
          "f7v", "f87r", "f34r", "f34v", "f40r", "f50r", "f50v", "f48v"]
HAND_SETS = ["lat14_cur_cambridge_ff128", "lat15_cur_bnf_lat14650", "lat15_hyb_berlin_oct511",
             "ita15_cur_bodl_canital160", "ita15_hum_strasbourg_1808"]


def mod(name):
    return importlib.import_module(name)


def jload(p):
    return json.loads(pathlib.Path(p).read_text())


# ------------------------------------------------------------------ (4) G1 on harder pseudo-pages
def run_jitter():
    c50, c51, c52 = mod("1050_controls"), mod("1051_pages"), mod("1052_align")
    jdir = WORK / "ctl_jit"
    if not (jdir / "index.json").exists():
        c50.build_jitter(jdir)
    c50.WORK = jdir
    idx = json.loads((jdir / "index.json").read_text())
    for pid in idx:                        # sequential: module overrides do not reach forkserver children
        pid, st, dt = c50.trace_one(pid)
        print("trace", pid, st, round(dt), flush=True)
    pdir = WORK / "pages_jit"
    pdir.mkdir(parents=True, exist_ok=True)
    c51.CTL, c51.OUT = jdir, pdir
    for pid in idx:
        c51.job_ctl(pid)
    c52.PAGES = pdir
    for start in ("serif", "uniform"):
        c52.ARGS.update(ctl_start=start, suffix=f"_jit_{start}", only_controls=True)
        c52.X.RES = WORK          # write em/junctions/lines under results105b/work
        (WORK / "work").mkdir(parents=True, exist_ok=True)
        c52.main()
    # mapping agreement
    ok = bad = 0
    for f in pdir.glob("*.json"):
        d = json.loads(f.read_text())
        ok += d["map_check"]["ok"]
        bad += d["map_check"]["bad"]
    out = {"pseudo_pages": len(idx), "mapping_agreement": ok / max(ok + bad, 1), "ok": ok, "bad": bad,
           "matched_lines": ok + bad, "tlines": sum(json.loads(f.read_text())["n_tlines"] for f in pdir.glob("*.json"))}
    for start in ("serif", "uniform"):
        J = jload(WORK / "work" / f"junctions_jit_{start}.json")
        S = [r["g"] for r in J if r["lab"] == "S"]
        N = [r["g"] for r in J if r["lab"] == "N"]
        out[f"auc_{start}"] = X.auc(S, N)
        out[f"per_ms_{start}"] = {s: X.auc([r["g"] for r in J if r["set"] == s + "_jit" and r["lab"] == "S"],
                                           [r["g"] for r in J if r["set"] == s + "_jit" and r["lab"] == "N"])
                                  for s in HAND_SETS}
    X.jdump(out, OUT / "g1_jitter.json")
    print(out, flush=True)


# ------------------------------------------------------------------ (1) round-106 offsets applied
def run_remap():
    """Manifest pages flagged by round 106 (t4_mapping_check): manifest line L is re-assigned to ZL line
    L + offset (round 106's best offset), then aligned with round 105's final EM widths and priors."""
    c52 = mod("1052_align")
    tok = X.L.load_corpus("voynich_running", version="10b")
    para = [t for t in tok if t.get("lt") == "paragraph"]
    TL = X.transcription_lines(para)
    import common86 as C86
    gaps, _ = C86.gap_map(tok)
    em = jload(X.RES / "em.json")
    lines = []
    for pid, k in sorted(R106_FLAG.items()):
        if k is None or not (X.ST_PAGES / f"{pid}.json").exists():
            continue
        d = jload(X.ST_PAGES / f"{pid}.json")
        if d["geometry"]["source"] != "manifest":
            continue
        tl = {t["ln"].split(":")[1]: t for t in TL.get(pid, []) if not t["brk"]}
        if not tl:
            continue
        hd = list(tl.values())[-1]["hd"]
        W = X.font_widths(hd)
        rows = X.manifest_rows(d["strokes"], d["geometry"])
        recs = []
        for lid, r in rows.items():
            try:
                tgt = str(int(lid) + k)
            except ValueError:
                continue
            if tgt in tl and len(tl[tgt]["units"]) >= 2:
                e = sum(X.unit_width(u, W) for u in tl[tgt]["units"])
                recs.append((r, tl[tgt], math.log(r["ink"] / e)))
        if not recs:
            continue
        s0 = float(np.median([x[2] for x in recs]))
        for r, t, lr in recs:
            if abs(lr - s0) >= X.LR_MAX:
                continue
            labs = list(t["labs"])
            g = gaps.get(t["ln"], set())
            for j in range(len(labs)):
                if labs[j] != "N" and (t["widx"][j] + 1) in g:
                    labs[j] = "D"
            hk = t["hd"] if t["hd"] in ("1", "2", "3", "5") else "x"
            lines.append({"set": "voynich", "em": f"voy_h{hk}", "page": pid, "key": t["ln"], "source": "manifest",
                          "hd": t["hd"], "se": t["se"], "cu": t["cu"], "units": t["units"], "labs": labs,
                          "pieces": [[a, b] for a, b in r["pieces"]], "lr": lr - s0, "offset": k})
    junc = []
    for ln in lines:
        grp = em[ln["em"]]
        pen = {tuple(int(x) for x in kk.split(",")): v for kk, v in grp["pen"].items()}
        r = c52.align_line((ln, grp["widths"], pen))
        if r is None:
            continue
        unitw = r["s"] * r["med_e"]
        for j, (lab, jv) in enumerate(zip(ln["labs"], r["jv"])):
            junc.append({"set": "voynich", "page": ln["page"], "key": ln["key"], "j": j + 1, "hd": ln["hd"],
                         "se": ln["se"], "cu": ln["cu"], "source": "manifest", "lab": lab, "left": ln["units"][j],
                         "right": ln["units"][j + 1], "g": jv["eg"] / unitw, "pmap": jv["pmap"], "anch": jv["pmap"] >= 0.9,
                         "map": jv["map"] if jv["map"] != "in" else -1})
    WORK.mkdir(parents=True, exist_ok=True)
    X.jdump(junc, WORK / "junctions_remap_r106.json")
    print("remapped pages", sorted({l["page"] for l in lines}), len(lines), "lines", len(junc), "junctions", flush=True)


# ------------------------------------------------------------------ (1)(2)(3) T1 variants
def t1_block(J, q4=True):
    J = [r for r in J if r["lab"] in ("S", "U", "N")]
    S = [r["g"] for r in J if r["lab"] == "S"]
    U = [r["g"] for r in J if r["lab"] == "U"]
    N = [r["g"] for r in J if r["lab"] == "N"]
    A = [r for r in J if r["anch"]]
    out = {"pages": len({r["page"] for r in J}), "n_S": len(S), "n_U": len(U), "n_N": len(N),
           "U_share_of_boundaries": len(U) / max(len(S) + len(U), 1),
           "auc_S_vs_N": X.auc(S, N), "auc_SorU_vs_N": X.auc(S + U, N), "auc_U_vs_N": X.auc(U, N) if U else None,
           "auc_S_vs_N_anchored": X.auc([r["g"] for r in A if r["lab"] == "S"], [r["g"] for r in A if r["lab"] == "N"]),
           "auc_SorU_vs_N_anchored": X.auc([r["g"] for r in A if r["lab"] != "N"], [r["g"] for r in A if r["lab"] == "N"]),
           "n_S_anchored": sum(r["lab"] == "S" for r in A)}
    if q4 and out["pages"] >= 4:
        q = X.q4_f1(J)
        out["onegly_ink_f1"] = q["onegly_ink_f1"]["mean"]
        out["ink_f1"] = q["ink_f1"]["mean"]
    return out


def run_t1():
    base = [r for r in jload(R105W / "junctions.json") if r["set"] == "voynich"]
    uni = jload(R105W / "junctions_u.json")
    rem = jload(WORK / "junctions_remap_r106.json")
    r106f = set(R106_FLAG)
    variants = {
        "base (4 round-46 pages excluded)": base,
        "+22 round-105 shift candidates excluded": [r for r in base if r["page"] not in FLAG22],
        "+round-106 t4 flagged pages excluded": [r for r in base if r["page"] not in r106f],
        "round-106 t4 offsets applied (flagged pages re-mapped)": [r for r in base if r["page"] not in r106f] + rem,
        "both lists excluded": [r for r in base if r["page"] not in r106f and r["page"] not in FLAG22],
        "uniform width start (as CATMuS)": uni,
    }
    sets = {"B23": lambda r: r["cu"] == "B" and r["hd"] in ("2", "3"),
            "B_hand2": lambda r: r["cu"] == "B" and r["hd"] == "2",
            "B_hand3": lambda r: r["cu"] == "B" and r["hd"] == "3",
            "A1_manifest": lambda r: r["hd"] == "1" and r["source"] == "manifest",
            "hand1_all": lambda r: r["hd"] == "1"}
    out = {"r106_flagged": R106_FLAG, "flag22": FLAG22, "variants": {}}
    for vn, J in variants.items():
        out["variants"][vn] = {sn: t1_block([r for r in J if c(r)], q4=(sn in ("B23", "A1_manifest"))) for sn, c in sets.items()}
        b, a = out["variants"][vn]["B23"], out["variants"][vn]["A1_manifest"]
        print(vn, "| B23", round(b["auc_S_vs_N"], 3), round(b["auc_SorU_vs_N"], 3), "U", round(b["U_share_of_boundaries"], 3),
              "| A1", round(a["auc_S_vs_N"], 3), round(a["auc_SorU_vs_N"], 3), "U", round(a["U_share_of_boundaries"], 3), flush=True)
    # controls: S-or-U is the same as S (no uncertain spaces)
    X.jdump(out, OUT / "t1_robust.json")


# ------------------------------------------------------------------ (5) T2 without cross-cell fallback
def run_t2():
    t2 = mod("1055_t2_closure")
    C = t2.C
    voy = C.K.with_par(C.K.voynich())
    gaps, _ = C.gap_map(voy)
    recs = C.records(voy, gaps)
    gap_idx = [i for i, r in enumerate(recs) if r["type"] == "gap"]
    eng = C.Engine(recs)
    seed = t2.SEED + 7000
    res = {"n_gap": len(gap_idx), "gap": eng.test(gap_idx, 1000, seed, True)}

    def match(levels, s):
        rng = __import__("random").Random(s)
        pools = {lv: collections.defaultdict(list) for lv in levels}
        for i, r in enumerate(recs):
            if r["type"] != "wl" or r["gapline"]:
                continue
            key = t2.runs(r, gaps)
            if "page" in pools:
                pools["page"][(r["pg"], key)].append(i)
            if "cell" in pools:
                pools["cell"][(r["cell"], key)].append(i)
        for d in pools.values():
            for v in d.values():
                rng.shuffle(v)
        used, pairs, lv = set(), [], collections.Counter()
        for gi in gap_idx:
            r = recs[gi]
            key = t2.runs(r, gaps)
            pick = None
            for name in levels:
                k2 = (r["pg"], key) if name == "page" else (r["cell"], key)
                for c in pools[name].get(k2, []):
                    if c not in used:
                        pick = c
                        lv[name] += 1
                        break
                if pick is not None:
                    break
            if pick is None:
                lv["unmatched (dropped)"] += 1
            else:
                used.add(pick)
                pairs.append((gi, pick))
        return pairs, dict(lv)
    for name, levels in (("page_or_same_cell", ("page", "cell")), ("page_only", ("page",))):
        zs = {m: [] for m in C.MEASURES}
        gz = {m: [] for m in C.MEASURES}
        lv0 = pairs0 = None
        for d in range(30):
            pairs, lv = match(levels, seed + 100 + d)
            if d == 0:
                pairs0, lv0 = pairs, lv
            rw = eng.test([b for _, b in pairs], 200, seed + 300 + d, True)
            rg = eng.test([a for a, _ in pairs], 200, seed + 400 + d, True)   # the matched gap subset itself
            for m in C.MEASURES:
                zs[m].append(rw.get(m, {}).get("z", float("nan")))
                gz[m].append(rg.get(m, {}).get("z", float("nan")))
        dt = C.dtest(eng, pairs0, 200, 40, seed + 500)
        cellrate = collections.Counter()
        for a, b in pairs0:
            cellrate[recs[a]["cell"]] += 1
        res[name] = {"match_levels_first_draw": lv0, "n_pairs": len(pairs0),
                     "matched_by_cell": dict(cellrate),
                     "gap_cell_counts": dict(collections.Counter(recs[i]["cell"] for i in gap_idx)),
                     "gap_matched_subset_z_median": {m: float(np.nanmedian(gz[m])) for m in C.MEASURES},
                     "rl_ref_z_median": {m: float(np.nanmedian(zs[m])) for m in C.MEASURES},
                     "rl_ref_z_sd": {m: float(np.nanstd(zs[m])) for m in C.MEASURES},
                     "D_rl": {m: {"z": dt[m]["z"], "p": dt[m]["p"]} for m in C.MEASURES}}
        print(name, lv0, {m: round(res[name]["rl_ref_z_median"][m], 2) for m in "GPW"},
              {m: (round(dt[m]["z"], 2), dt[m]["p"]) for m in "GPW"}, flush=True)
    res["gap_all_z"] = {m: res["gap"][m]["z"] for m in C.MEASURES}
    X.jdump(res, OUT / "t2_robust.json")


# ------------------------------------------------------------------ (2)(6) T3 robustness
def run_t3():
    t3 = mod("1054_t3_compression")
    lines = [l for l in jload(R105W / "lines.json") if l["set"] == "voynich"]
    J = [r for r in jload(R105W / "junctions.json") if r["set"] == "voynich"]
    jby = collections.defaultdict(dict)
    for j in J:
        jby[j["key"]][j["j"]] = j
    rng = np.random.default_rng(t3.SEED + 500)
    out = {}
    for thr in (0.9, 0.7):
        fin, mid, E = t3.build(lines, J, thr)
        lkey = {l["key"]: l for l in lines}
        # raw widths in em (piece width / s) for finals and mid-line tokens
        for f in fin:
            l = lkey[f["key"]]
            f["raw"] = (f["x1"] - f["x0"]) / l["s"]
        midraw = collections.defaultdict(list)
        for l in lines:
            for i, t in enumerate(t3.mid_tokens(l, jby[l["key"]], thr)):
                fw = X.unit_width(t["unit"], X.font_widths(l["hd"]))
                midraw[(t["unit"], l["hd"], l["se"])].append(t["w"] * fw)
                midraw[(t["unit"], l["hd"])].append(t["w"] * fw)
                midraw[(t["unit"],)].append(t["w"] * fw)
        cover = collections.Counter()
        fin_n = []
        for f in fin:
            ref = None
            for key, lvl in (((f["unit"], f["hd"], f["se"]), "hand_section"), ((f["unit"], f["hd"]), "hand"),
                             ((f["unit"],), "glyph")):
                if len(midraw.get(key, [])) >= 5:
                    ref = float(np.median(midraw[key]))
                    cover[lvl] += 1
                    break
            if ref is None:
                cover["none (dropped)"] += 1
                continue
            fin_n.append(dict(f, w=f["raw"] / ref))
        res = {"n_final": len(fin), "midline_norm_coverage": dict(cover)}
        # (a) mid-line normalisation, pooled terciles
        rl = np.array([f["r_left"] for f in fin_n])
        tt = t3.thirds(rl)
        res["midline_norm_pooled_thirds"] = t3.class_stats([dict(f, third=int(t)) for f, t in zip(fin_n, tt)], rng)
        # (b) within-page terciles (font v3 normalisation as round 105, and mid-line normalisation)
        for nm, src in (("fontv3_within_page", fin), ("midline_within_page", fin_n)):
            byp = collections.defaultdict(list)
            for f in src:
                byp[f["page"]].append(f)
            rec = []
            for p, fs in byp.items():
                if len(fs) < 3:
                    continue
                t = t3.thirds(np.array([f["r_left"] for f in fs]))
                rec += [dict(f, third=int(x)) for f, x in zip(fs, t)]
            res[nm] = {"n": len(rec), "classes": t3.class_stats(rec, rng)}
        # (c) drop-out of the final glyph (not alone in the last piece) by room third, all lines
        allr = []
        for l in lines:
            m = len(l["pieces"])
            p = l["post_last"].get(str(m - 1), 0.0)
            e = E[l["page"]]
            allr.append({"page": l["page"], "unit": l["units"][-1], "measured": p >= thr,
                         "r_right": (e - l["pieces"][-1][1]) / l["s"], "r_lastpiece_left": (e - l["pieces"][-1][0]) / l["s"]})
        dro = {}
        for room in ("r_right", "r_lastpiece_left"):
            byp = collections.defaultdict(list)
            for a in allr:
                byp[a["page"]].append(a)
            rows = []
            for p, aa in byp.items():
                if len(aa) < 3:
                    continue
                t = t3.thirds(np.array([a[room] for a in aa]))
                rows += [dict(a, third=int(x)) for a, x in zip(aa, t)]
            d = {}
            for cls, cs in (("all", None), ("MGN", {"m", "g", "n"}), ("y", {"y"})):
                sub = [r for r in rows if cs is None or r["unit"] in cs]
                d[cls] = {"n_by_third": [sum(r["third"] == k for r in sub) for k in range(3)],
                          "dropout_tight_mid_loose": [1 - float(np.mean([r["measured"] for r in sub if r["third"] == k]))
                                                      if any(r["third"] == k for r in sub) else None for k in range(3)]}
                # permutation of thirds within page for tight-minus-loose drop-out difference
                obs = d[cls]["dropout_tight_mid_loose"]
                if None not in obs:
                    diff0 = obs[0] - obs[2]
                    pg = np.array([r["page"] for r in sub])
                    th = np.array([r["third"] for r in sub])
                    me = np.array([r["measured"] for r in sub])
                    idx = {p: np.where(pg == p)[0] for p in set(pg)}
                    nd = []
                    for _ in range(2000):
                        t2_ = th.copy()
                        for p, ix in idx.items():
                            t2_[ix] = rng.permutation(th[ix])
                        nd.append((1 - me[t2_ == 0].mean()) - (1 - me[t2_ == 2].mean()))
                    nd = np.array(nd)
                    d[cls]["tight_minus_loose"] = diff0
                    d[cls]["p_perm_two_sided"] = float((1 + np.sum(np.abs(nd) >= abs(diff0) - 1e-12)) / (len(nd) + 1))
            dro[room] = d
        res["final_dropout_within_page_thirds"] = dro
        # (d) whole final word width
        words = []
        for l in lines:
            labs = l["labs"]
            bidx = [i for i, x in enumerate(labs) if x in ("S", "U")]
            if not bidx:
                continue
            j0 = bidx[-1] + 1                        # junction (1-based) before the final word
            jv = jby[l["key"]].get(j0)
            if not jv or jv["pmap"] < thr or jv["map"] is None or jv["map"] < 1 or jv["map"] > len(l["pieces"]) - 1:
                continue
            start = l["pieces"][jv["map"]][0]
            wu = l["units"][j0:]
            fw = X.font_widths(l["hd"])
            ew = sum(X.unit_width(u, fw) for u in wu)
            words.append({"page": l["page"], "key": l["key"], "unit": l["units"][-1], "hd": l["hd"], "se": l["se"],
                          "w": (l["pieces"][-1][1] - start) / l["s"] / ew, "r_word_left": (E[l["page"]] - start) / l["s"]})
        byp = collections.defaultdict(list)
        for w in words:
            byp[w["page"]].append(w)
        rec = []
        for p, ww in byp.items():
            if len(ww) < 3:
                continue
            t = t3.thirds(np.array([w["r_word_left"] for w in ww]))
            rec += [dict(w, third=int(x)) for w, x in zip(ww, t)]
        res["final_word_width_within_page"] = {"n": len(rec), "classes": t3.class_stats(rec, rng)}
        out[f"thr_{thr}"] = res
        X.jdump(out, OUT / "t3_robust.json")
        print(thr, "done", flush=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    {"jitter": run_jitter, "remap": run_remap, "t1": run_t1, "t2": run_t2, "t3": run_t3}[sys.argv[1]]()
