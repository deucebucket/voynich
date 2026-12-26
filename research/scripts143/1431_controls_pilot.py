#!/usr/bin/env python3
"""Round 143 Step 1: Blind Controls Pilot for #121 (Rosettes Foldout f85-f86 / fRos).

Pilots:
  1) PC-REG-CLASS: 30 seeds classifying 150-token samples of non-fRos labels vs paragraph prose by prefix JSD -> 100%.
  2) PC-ROS-LINK: 30 seeds planting 12 rare shared words into synthetic fRos-sized (157) & zodiac-sized (300) sets
     -> >= 95% power at p < 0.01 on idf_overlap.
  3) NC-ROS-SHUF: 50 random splits of non-fRos label pool -> FPR <= 0.10.
Does NOT evaluate real fRos words.
Writes results143/controls_pilot143.json.
"""
import collections
import json
import math
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
RES = WT / "results143"
RES.mkdir(parents=True, exist_ok=True)
T0 = time.time()


def prefix_profile(words):
    """4-bin word-initial profile: [qo-, ot/ok-, other_o-, non_o-]."""
    c = np.zeros(4, dtype=np.float64)
    for w in words:
        if w.startswith("qo"):
            c[0] += 1
        elif w.startswith(("ot", "ok")):
            c[1] += 1
        elif w.startswith("o"):
            c[2] += 1
        else:
            c[3] += 1
    c += 0.5
    return c / c.sum()


def jsd_bits(p, q):
    m = 0.5 * (p + q)
    return float(0.5 * (np.sum(p * np.log2(p / m)) + np.sum(q * np.log2(q / m))))


def main():
    rng = np.random.default_rng(1432026)
    non_ros_labels = []
    non_ros_prose = []
    run_df = collections.defaultdict(set)
    with open(WT / "data" / "eva_words.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            pg = r["page_id"]
            if pg == "fRos":
                continue
            lt = r.get("locus_type") or ""
            w = r["word"]
            if len(lt) >= 2 and lt[1] == "P":
                non_ros_prose.append(w)
                run_df[w].add(pg)
            elif len(lt) >= 2 and lt[1] == "L" and len(w) >= 2:
                non_ros_labels.append(w)

    n_pgs = max(1, len({pg for s in run_df.values() for pg in s}))
    idf = {w: math.log((n_pgs + 1.0) / (len(pgs) + 1.0)) for w, pgs in run_df.items()}
    def_idf = math.log(n_pgs + 1.0)

    # 1) PC-REG-CLASS: split non-fRos labels & prose into train/test halves and classify 30 random 150-tok draws each
    mid_l, mid_p = len(non_ros_labels) // 2, len(non_ros_prose) // 2
    ref_L = prefix_profile(non_ros_labels[:mid_l])
    ref_P = prefix_profile(non_ros_prose[:mid_p])
    test_L = np.asarray(non_ros_labels[mid_l:], dtype=object)
    test_P = np.asarray(non_ros_prose[mid_p:], dtype=object)
    corr_l = corr_p = 0
    for _ in range(30):
        sl = test_L[rng.choice(len(test_L), size=150, replace=False)]
        sp = test_P[rng.choice(len(test_P), size=150, replace=False)]
        pl = prefix_profile(sl)
        pp = prefix_profile(sp)
        if jsd_bits(pl, ref_L) < jsd_bits(pl, ref_P):
            corr_l += 1
        if jsd_bits(pp, ref_P) < jsd_bits(pp, ref_L):
            corr_p += 1
    pc_reg = {
        "n_seeds": 30,
        "label_acc": round(corr_l / 30.0, 4),
        "prose_acc": round(corr_p / 30.0, 4),
        "pass": bool(corr_l == 30 and corr_p == 30),
    }
    print("PC-REG-CLASS:", pc_reg)

    # 2) PC-ROS-LINK & 3) NC-ROS-SHUF
    arr = np.asarray(non_ros_labels, dtype=object)
    n_a, n_b = 157, 300
    def idf_ov(ta, tb):
        return sum(idf.get(w, def_idf) for w in (set(ta) & set(tb)))

    hits_link = 0
    for s in range(30):
        p = arr[rng.permutation(len(arr))].tolist()
        ta, tb = p[:n_a], p[n_a:n_a + n_b]
        for j in range(12):
            pw = f"__ROSPLANT_{s}_{j}__"
            ta[j] = pw; tb[j] = pw
        mod = np.asarray(ta + tb + p[n_a + n_b:], dtype=object)
        obs = idf_ov(ta, tb)
        null_v = np.empty(250)
        for t in range(250):
            idx = rng.permutation(len(mod))
            null_v[t] = idf_ov(mod[idx[:n_a]], mod[idx[n_a:n_a + n_b]])
        if (1 + np.sum(null_v >= obs - 1e-12)) / 251 < 0.01:
            hits_link += 1
    pc_link = {"n_seeds": 30, "planted": 12, "power_p01": round(hits_link / 30.0, 4), "pass": bool(hits_link / 30.0 >= 0.95)}
    print("PC-ROS-LINK:", pc_link)

    # NC-ROS-SHUF
    ref_null = np.empty(1000)
    for t in range(1000):
        idx = rng.permutation(len(arr))
        ref_null[t] = idf_ov(arr[idx[:n_a]], arr[idx[n_a:n_a + n_b]])
    fp = 0
    for _ in range(50):
        idx = rng.permutation(len(arr))
        v = idf_ov(arr[idx[:n_a]], arr[idx[n_a:n_a + n_b]])
        if (1 + np.sum(ref_null >= v - 1e-12)) / 1001 < 0.05:
            fp += 1
    nc_shuf = {"n_seeds": 50, "fpr_p05": round(fp / 50.0, 4), "pass": bool(fp / 50.0 <= 0.10)}
    print("NC-ROS-SHUF:", nc_shuf)

    all_pass = bool(pc_reg["pass"] and pc_link["pass"] and nc_shuf["pass"])
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "PC_REG_CLASS": pc_reg,
        "PC_ROS_LINK": pc_link,
        "NC_ROS_SHUF": nc_shuf,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "controls_pilot143.json").write_text(json.dumps(out, indent=2))
    print("ALL CONTROLS PASS:", all_pass, "elapsed:", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
