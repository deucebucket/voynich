#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 67 Test 1 tests (prereg: A1/A2, controls, audit sheet, secondary).

  python3 672_abrasion.py  -> results67/abrasion.json, results67/audit_sheet.png
"""
import json
import random
import re
import sys
from collections import Counter, defaultdict

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import lib67 as G  # noqa: E402

N_NULL = 10000


def parse_tags(path, key):
    out = {}
    for line in open(path):
        line = line.split("#")[0].strip()
        if not line:
            continue
        m = re.match(r"([A-Z]{4}):\s*(.*)", line)
        code, rest = m.group(1), m.group(2)
        kv = dict(x.split("=", 1) for x in rest.split())
        out[key[code]] = kv
    return out


def kappa(a, b):
    a, b = np.asarray(a), np.asarray(b)
    cats = sorted(set(a) | set(b))
    po = float((a == b).mean())
    pe = sum(float((a == c).mean()) * float((b == c).mean()) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else None


def contrasts(D):
    """D: (F, 5) -> c[f, k] = D[f,k] - mean of the other four."""
    s = D.sum(1, keepdims=True)
    return D - (s - D) / 4


def region_test(D, k, n=N_NULL, seed=6703, alt="greater"):
    C = contrasts(D)
    obs = float(C[:, k].mean())
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, 5, size=(n, len(D)))
    null = C[np.arange(len(D))[None, :], pick].mean(1)
    mu, sd = float(null.mean()), float(null.std())
    if alt == "greater":
        p = float((1 + (null >= obs).sum()) / (n + 1))
    else:
        p = float((1 + (np.abs(null - mu) >= abs(obs - mu)).sum()) / (n + 1))
    return {"n": int(len(D)), "obs": obs, "null_mean": mu, "null_sd": sd, "z": (obs - mu) / sd if sd else None,
            "ratio": obs / mu if mu else None, "p": p}


def seeds30(D, k):
    zs, ps = [], []
    for s in range(30):
        r = region_test(D, k, 1000, 67300 + s)
        zs.append(r["z"])
        ps.append(r["p"])
    return {"z_mean": float(np.mean(zs)), "z_sd": float(np.std(zs)), "p_min": min(ps), "p_max": max(ps)}


def gblur(a, sigma):
    r = max(1, int(3 * sigma))
    x = np.arange(-r, r + 1)
    k = np.exp(-x ** 2 / (2 * sigma ** 2))
    k /= k.sum()
    p = np.pad(a, r, mode="reflect")
    p = np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), 0, p)
    p = np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), 1, p)
    return p


def haze(lab, Lv):
    L = lab[..., 0]
    C = np.hypot(lab[..., 1], lab[..., 2])
    hz = ~(L < Lv - 45) & ~(C >= 14)
    return float(np.clip(Lv - L[hz], 0, 45).mean()) if hz.mean() >= 0.3 else None


def planted_D(lab, Lv, h, bgh, alpha):
    lab = lab.copy()
    Lb = gblur(lab[..., 0], max(0.5, 0.02 * h))
    lab[..., 0] = (1 - alpha) * Lb + alpha * (Lv - 18)
    lab[..., 1] *= (1 - alpha)
    lab[..., 2] *= (1 - alpha)
    hz = haze(lab, Lv)
    return None if hz is None else hz - bgh


def main():
    key = json.load(open(G.DATA / "tile_key.json"))
    t1 = parse_tags(G.DATA / "tags_pass1.txt", key["pass1"])
    t2 = parse_tags(G.DATA / "tags_pass2.txt", key["pass2"])
    out = {"tags": {"n_pass1": len(t1), "n_pass2": len(t2)}}
    common = sorted(set(t1) & set(t2))
    pv = lambda t: t["pelvis"] == "visible"
    cv = lambda t: t["chest"] == "visible"
    rp = lambda t: "pelvis" in t["rubbed"].split(",")
    out["tags"]["kappa"] = {
        "pelvis_visible": kappa([pv(t1[f]) for f in common], [pv(t2[f]) for f in common]),
        "chest_visible": kappa([cv(t1[f]) for f in common], [cv(t2[f]) for f in common]),
        "rubbed_pelvis": kappa([rp(t1[f]) for f in common], [rp(t2[f]) for f in common]),
        "rubbed_any": kappa([t1[f]["rubbed"] != "none" for f in common], [t2[f]["rubbed"] != "none" for f in common]),
        "breasts": kappa([t1[f]["breasts"] for f in common], [t2[f]["breasts"] for f in common]),
        "n_common": len(common)}
    out["tags"]["agreement"] = {k: float(np.mean([fn(t1[f]) == fn(t2[f]) for f in common]))
                                for k, fn in (("pelvis_visible", pv), ("chest_visible", cv), ("rubbed_pelvis", rp))}
    out["tags"]["pass2_rubbed_nonnone"] = sum(t2[f]["rubbed"] != "none" for f in common)

    recs = {r["fid"]: r for r in json.load(open(G.RES / "patches.json"))}
    figs = {f["fid"]: f for f in G.figures()}

    def Dmat(fids, field="D"):
        rows, keep = [], []
        for f in fids:
            r = recs[f]
            if not r["regions"]:
                continue
            vals = [r["regions"][g][field] for g in G.R5]
            if any(v is None for v in vals):
                continue
            rows.append(vals)
            keep.append(f)
        return np.array(rows, float), keep

    tests = {}
    sets = {"A1": ("pelvis", [f for f in recs if pv(t1[f])]), "A2": ("chest", [f for f in recs if cv(t1[f])])}
    for name, (reg, fids) in sets.items():
        k = G.R5.index(reg)
        D, keep = Dmat(fids)
        r = region_test(D, k)
        r["seeds30"] = seeds30(D, k)
        r["n_visible_tagged"] = len(fids)
        for sec in ("bath", "zodiac"):
            idx = [i for i, f in enumerate(keep) if recs[f]["section"] == sec]
            r[f"{sec}"] = region_test(D[idx], k, seed=6703) if len(idx) >= 10 else None
        Di, _ = Dmat(keep, "D_ink")
        r["ink_share_two_sided"] = region_test(Di, k, alt="two")
        r["fids"] = keep
        tests[name] = r
    ps = [tests["A1"]["p"], tests["A2"]["p"]]
    out["tests"] = tests

    # ---- region profile (descriptive)
    prof = {}
    for sec in ("bath", "zodiac", "all"):
        prof[sec] = {}
        for g in G.REGIONS:
            v = [recs[f]["regions"][g]["D"] for f in recs if recs[f]["regions"] and recs[f]["regions"][g]["D"] is not None
                 and (sec == "all" or recs[f]["section"] == sec)]
            prof[sec][g] = {"n": len(v), "mean": float(np.mean(v)), "se": float(np.std(v) / np.sqrt(len(v)))}
    out["region_profile_D"] = prof

    # ---- A3 zodiac nude vs clothed
    cl = json.load(open(G.BASE / "data64" / "figures_pass1.json"))
    zf = [f for f in recs if recs[f]["section"] == "zodiac" and f in cl and cl[f]["clothing"] in ("nude", "clothed")]
    D, keep = Dmat(zf)
    c = contrasts(D)[:, G.R5.index("pelvis")]
    lab = np.array([cl[f]["clothing"] == "nude" for f in keep])
    panel = np.array([recs[f]["page"] for f in keep])
    obs = c[lab].mean() - c[~lab].mean()
    rng = np.random.default_rng(6707)
    null = []
    for _ in range(N_NULL):
        L2 = lab.copy()
        for p in set(panel):
            ix = np.where(panel == p)[0]
            L2[ix] = rng.permutation(L2[ix])
        null.append(c[L2].mean() - c[~L2].mean())
    null = np.array(null)
    out["A3_nude_vs_clothed"] = {"n_nude": int(lab.sum()), "n_clothed": int((~lab).sum()), "obs": float(obs),
                                 "null_mean": float(null.mean()), "null_sd": float(null.std()),
                                 "p_greater": float((1 + (null >= obs).sum()) / (N_NULL + 1))}

    # ---- positive control (planted erasure)
    arr = np.load(G.BASE / "var" / "round67" / "patch_arrays.npz")
    pos = {}
    for name, reg in (("A1", "pelvis"), ("A2", "chest")):
        keep = tests[name]["fids"]
        D, _ = Dmat(keep)
        k = G.R5.index(reg)
        res = {}
        for label, alpha, share in (("main", 0.5, 0.25), ("weak", 0.25, 0.10)):
            ps_ = []
            for s in range(6710, 6740):
                rng = random.Random(f"{s}|{name}|{label}")
                chosen = rng.sample(range(len(keep)), round(share * len(keep)))
                D2 = D.copy()
                for i in chosen:
                    f = keep[i]
                    a = arr[f"{f}|{reg}"]
                    bgh = float(arr[f"{f}|{reg}|bghaze"][0])
                    d = planted_D(a, recs[f]["Lv"], recs[f]["h"], bgh, alpha)
                    if d is not None:
                        D2[i, k] = d
                ps_.append(region_test(D2, k, 2000, s)["p"])
            res[label] = {"alpha": alpha, "share": share, "p": ps_, "n_p01": sum(p < 0.01 for p in ps_),
                          "median_p": float(np.median(ps_))}
        pos[name] = res
    out["positive_control"] = pos

    # ---- negative control (random placements)
    rnd = json.load(open(G.RES / "patches_random.json"))
    neg = {}
    for name, reg in (("A1", "pelvis"), ("A2", "chest")):
        want = set(tests[name]["fids"])
        k = G.R5.index(reg)
        ps_ = []
        for s, rows in rnd.items():
            M = [[r["D"][g] for g in G.R5] for r in rows if r["fid"] in want and all(r["D"][g] is not None for g in G.R5)]
            M = np.array(M, float)
            ps_.append(region_test(M, k, 2000, int(s))["p"])
        neg[name] = {"p": ps_, "n_p05": sum(p < 0.05 for p in ps_)}
    out["negative_control"] = neg

    # ---- Holm over the image tests is done jointly with V1-V4 in the report step; store raw p
    out["family_raw_p"] = {"A1": ps[0], "A2": ps[1]}

    # ---- by-eye rubbed tags (descriptive)
    mentions = Counter()
    for f, t in t1.items():
        if t["rubbed"] != "none":
            for g in t["rubbed"].split(","):
                mentions[g] += 1
    out["rubbed_by_eye_pass1"] = {"figures": sum(t["rubbed"] != "none" for t in t1.values()), "mentions": dict(mentions),
                                  "figures_list": {f: t["rubbed"] for f, t in t1.items() if t["rubbed"] != "none"}}

    # ---- Owner's figures (anecdotal)
    def find(page_img, x, y, norm=True):
        best = None
        for f in figs.values():
            if f["image"] != page_img:
                continue
            W, H = G.image_size(page_img)
            px, py = (x * W, y * H) if norm else (x, y)
            b = f["box"]
            if b[0] <= px <= b[2] and b[1] <= py <= b[3]:
                area = (b[2] - b[0]) * (b[3] - b[1])
                if best is None or area < best[0]:
                    best = (area, f["fid"])
        return best[1] if best else None

    def pct(fid, reg):
        k = G.R5.index(reg)
        D, keep = Dmat(list(recs))
        C = contrasts(D)[:, k]
        if fid not in keep:
            return None
        v = C[keep.index(fid)]
        return {"contrast": float(v), "percentile": float((C < v).mean() * 100),
                "D": {g: recs[fid]["regions"][g]["D"] for g in G.REGIONS}}

    jf = {}
    f76 = find("0138-f76v.jpg", 0.26, 0.43)
    jf["f76v_red_object_woman"] = {"fid": f76, "tags": t1.get(f76), "pelvis": pct(f76, "pelvis") if f76 else None}
    fz = find("0130-71v-and-72r.jpg", 0.22008, 0.52926)
    # The workshop pin (0.220, 0.529) lies on empty vellum inside f71v and in no figure box; the figure in
    # Owner's crop (docs/ideas/img/f71v-72r-figure-genital-detail.jpg) was matched by eye to f72r2_m15
    # (Gemini, middle ring; the figure Stolfi discusses).  f72r2_m01 is a second figure with a similar form.
    jf["owner_anatomical_tag_71v72r"] = {"pin_in_figure_box": fz, "matched_by_eye": "f72r2_m15",
                                    "tags": t1.get("f72r2_m15"), "pelvis": pct("f72r2_m15", "pelvis"),
                                    "also_by_eye_f72r2_m01": {"tags": t1.get("f72r2_m01"), "pelvis": pct("f72r2_m01", "pelvis")}}
    out["owner_figures"] = jf

    json.dump(out, open(G.RES / "abrasion.json", "w"), indent=1)

    # ---- localisation audit sheet (40 seeded A1 figures)
    rng = random.Random(6704)
    aud = rng.sample(tests["A1"]["fids"], 40)
    font = ImageFont.load_default(size=18)
    T = 260
    sheet = Image.new("RGB", (8 * (T + 10), 5 * (T + 30)), "white")
    dr = ImageDraw.Draw(sheet)
    byimg = defaultdict(list)
    for i, f in enumerate(aud):
        byimg[figs[f]["image"]].append((i, f))
    cols = {"head": (120, 120, 120), "chest": (0, 120, 255), "abdomen": (0, 170, 0), "pelvis": (255, 0, 0),
            "thigh": (255, 160, 0), "leg": (160, 0, 160)}
    for name, lst in byimg.items():
        im = Image.open(G.SRC / name).convert("RGB")
        for i, f in lst:
            fg = figs[f]
            T0, u, v, h = G.geometry(fg)
            bx, by = fg["body"]
            r = 0.75 * h
            crop = im.crop((int(bx - r), int(by - r), int(bx + r), int(by + r)))
            d = ImageDraw.Draw(crop)
            for g in G.REGIONS:
                c = G.patch_centre(fg, g)
                pts = []
                for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
                    p = c + a * G.PATCH_L * h / 2 * u + b * G.PATCH_W * h / 2 * v
                    pts.append((p[0] - (bx - r), p[1] - (by - r)))
                d.polygon(pts, outline=cols[g], width=max(2, int(h / 120)))
            crop = crop.resize((T, T))
            X, Y = (i % 8) * (T + 10), (i // 8) * (T + 30)
            sheet.paste(crop, (X, Y + 24))
            dr.text((X, Y + 2), f"{i:02d} {f}", fill="black", font=font)
    sheet.save(G.RES / "audit_sheet.png")
    json.dump({"order": aud}, open(G.RES / "audit_order.json", "w"), indent=1)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk in ("n", "obs", "z", "p")} for k, v in tests.items()}))
    print("pos", {k: {l: v[l]["n_p01"] for l in v} for k, v in pos.items()}, "neg", {k: v["n_p05"] for k, v in neg.items()})


if __name__ == "__main__":
    main()
