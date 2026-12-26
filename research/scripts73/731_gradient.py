#!/usr/bin/env python3
"""Round 73: Voynich room gradient (prereg scripts73/PREREG73_ROOM_GRADIENT.md).

H1 R_img (round-47 boxed lines, 90 pages) and H2 R_txt (all pages), G vs all others, within-page
trend with 5,000 within-page permutations, OR per third with page fixed effects (1,000 page
bootstraps); secondary family (G vs O on both, local edge, room before the last word); cells;
PC-plant power control (OR 1.5 and 1.3, 200 plants x 1,000 permutations).

  python3 scripts73/731_gradient.py   -> results73/gradient.json
"""
import sys, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common73 as M  # noqa: E402

N_PERM = 5000
N_BOOT = 1000
N_PLANT = 200
PLANT_PERM = 1000


def plant_power(t, pages, share, odds, seed):
    t = np.asarray(t, float)
    beta = np.log(odds)
    lo, hi = -20.0, 20.0
    for _ in range(80):
        a = (lo + hi) / 2
        p = 1 / (1 + np.exp(-(a + beta * t)))
        lo, hi = (a, hi) if p.mean() < share else (lo, a)
    p = 1 / (1 + np.exp(-(a + beta * t)))
    pn = M.PermNull(t, pages, PLANT_PERM, seed)
    rng = np.random.default_rng(seed + 1)
    det, zs, ors = [], [], []
    for _ in range(N_PLANT):
        y = (rng.random(len(p)) < p).astype(float)
        r = pn.test(y)
        det.append(r["p_one"] < 0.05)
        zs.append(r["z"])
        ors.append(M.fe_logit(y, t, pages))
    return {"odds_ratio_planted": odds, "n_plants": N_PLANT, "perms_per_plant": PLANT_PERM,
            "detect_rate_p_lt_0.05": float(np.mean(det)), "z_mean": float(np.mean(zs)),
            "OR_est_mean": float(np.nanmean(ors))}


def main():
    voy, rows = M.voynich()
    out = {"prereg": "scripts73/PREREG73_ROOM_GRADIENT.md"}
    # ---------------- image
    recs, _ = M.image_recs()
    pg_i = [x["pg"] for x in recs]
    cls_i = np.array([x["cls"] for x in recs])
    yG_i = (cls_i == "G").astype(float)
    gap = np.array([x["gap"] for x in recs])
    order_i = np.arange(len(recs))
    out["H1_img_G_vs_all"], (t_img, _, p_img) = M.gradient(-gap, yG_i, pg_i, N_PERM, 7301, N_BOOT, order_i)
    print("H1", {k: out["H1_img_G_vs_all"][k] for k in ("z", "p_one", "OR_per_third", "P_by_third")}, flush=True)
    # ---------------- text
    E = [r for r in rows if r["eligible"]]
    pg_t = [r["pg"] for r in E]
    cls_t = np.array([r["cls"] for r in E])
    yG_t = (cls_t == "G").astype(float)
    pre = np.array([r["pre"] for r in E])
    order_t = np.array([r["k"] for r in E])
    out["H2_txt_G_vs_all"], (t_txt, _, p_txt) = M.gradient(pre, yG_t, pg_t, N_PERM, 7302, N_BOOT, order_t)
    print("H2", {k: out["H2_txt_G_vs_all"][k] for k in ("z", "p_one", "OR_per_third", "P_by_third")}, flush=True)
    out["holm_primary"] = M.holm({"H1": out["H1_img_G_vs_all"]["p_one"], "H2": out["H2_txt_G_vs_all"]["p_one"]})
    # ---------------- secondary
    sec = {}
    selo = cls_i != "Y"
    sec["S1_img_G_vs_O"], _ = M.gradient(-gap[selo], yG_i[selo], np.array(pg_i)[selo], N_PERM, 7303, N_BOOT, order_i[selo])
    selt = cls_t != "Y"
    sec["S2_txt_G_vs_O"], _ = M.gradient(pre[selt], yG_t[selt], np.array(pg_t)[selt], N_PERM, 7304, N_BOOT, order_t[selt])
    gl = np.array([x["gap_loc"] for x in recs])
    sec["S3_img_local_edge"], _ = M.gradient(-gl, yG_i, pg_i, N_PERM, 7305, N_BOOT, order_i)
    rb = np.array([x["room_before"] for x in recs])
    sec["S4_img_room_before"], _ = M.gradient(-rb, yG_i, pg_i, N_PERM, 7306, N_BOOT, order_i)
    out["secondary"] = sec
    out["holm_secondary"] = M.holm({k: v["p_one"] for k, v in sec.items()})
    for k, v in sec.items():
        print(k, round(v["z"], 2), round(v["p_one"], 4), round(v["OR_per_third"], 3), flush=True)
    # ---------------- descriptive: m and g separately, Y share by third
    out["descr"] = {}
    for nm, yy in (("Y_txt", (cls_t == "Y").astype(float)), ("m_only_txt", np.array([voy[r["idx"][-1]]["u"][-1] == "m" for r in E], float)),
                   ("g_only_txt", np.array([voy[r["idx"][-1]]["u"][-1] == "g" for r in E], float))):
        r, _ = M.gradient(pre, yy, pg_t, 2000, 7307, 0, order_t)
        out["descr"][nm] = {k: r[k] for k in ("z", "p_one", "OR_per_third", "P_by_third", "share")}
    # ---------------- cells (R_txt)
    cell = np.array([f"{voy[r['idx'][-1]].get('se')}|{voy[r['idx'][-1]].get('cu')}" for r in E])
    cells = {}
    for c, n in collections.Counter(cell.tolist()).most_common():
        if n < 150:
            continue
        s = cell == c
        r, _ = M.gradient(pre[s], yG_t[s], np.array(pg_t)[s], 2000, 7308, 0, order_t[s])
        cells[c] = {k: r[k] for k in ("n_lines", "n_pages", "share", "z", "p_one", "OR_per_third", "P_by_third")}
    out["cells_txt"] = cells
    # ---------------- PC-plant
    share_t, share_i = float(yG_t.mean()), float(yG_i.mean())
    out["PC_plant"] = {
        "txt_OR1.5": plant_power(t_txt, p_txt, share_t, 1.5, 7310),
        "txt_OR1.3": plant_power(t_txt, p_txt, share_t, 1.3, 7311),
        "img_OR1.5": plant_power(t_img, p_img, share_i, 1.5, 7312),
        "img_OR1.3": plant_power(t_img, p_img, share_i, 1.3, 7313),
    }
    print("plant", {k: v["detect_rate_p_lt_0.05"] for k, v in out["PC_plant"].items()}, flush=True)
    M.jdump(out, M.RES / "gradient.json")


if __name__ == "__main__":
    main()
