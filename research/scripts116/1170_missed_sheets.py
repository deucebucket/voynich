#!/usr/bin/env python3
"""Round 116 step 10: by-eye precision of the "possibly missed symbols" (prereg section 6).

render: seeded sample of 80 candidates from data116/missed_symbols.json, stratified by confidence tercile;
        sheets var/round116/sheets/missed/m_NN.jpg with 8 numbered panels each: the deskew-free page crop around
        the candidate (6 p wide, 2.4 p tall) with the candidate box in red.  No reading, type or class is shown.
score:  results116/gold/raw/MISSED*.json  [{"id": "m01-3", "answer": "y|n|u"}] -> results116/missed_eval.json
        precision = y / (y + n), Wilson 95% CI; also by confidence tercile.
Usage: 1170_missed_sheets.py render | score
"""
import json
import math
import random
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib116 as L  # noqa: E402
import cv2  # noqa: E402

OUTD = L.VAR / "sheets" / "missed"
N = 80


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]


def render():
    M = json.loads((L.DATA / "missed_symbols.json").read_text())["spots"]
    rng = random.Random(L.SEED)
    confs = np.array([m["conf"] for m in M])
    q = np.quantile(confs, [1 / 3, 2 / 3]) if len(M) else [0, 0]
    terc = [[m for m in M if m["conf"] < q[0]], [m for m in M if q[0] <= m["conf"] < q[1]], [m for m in M if m["conf"] >= q[1]]]
    pick = []
    for i, t in enumerate(terc):
        rng.shuffle(t)
        pick += [dict(m, tercile=i) for m in t[:N // 3 + (1 if i < N % 3 else 0)]]
    rng.shuffle(pick)
    lines = {r["id"].replace(".", ":"): r for rs in L.load_lines().values() for r in rs}
    OUTD.mkdir(parents=True, exist_ok=True)
    key = []
    imgs = {}
    for s in range(0, len(pick), 8):
        panels = []
        for j, m in enumerate(pick[s:s + 8]):
            if m["page"] not in imgs:
                imgs = {m["page"]: L.load_rgb(m["page"])}
            im = imgs[m["page"]]
            H, W = im.shape[:2]
            p = lines[m["line"]]["p"]
            bx = [m["box"][0] * W, m["box"][1] * H, m["box"][2] * W, m["box"][3] * H]
            cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
            x0, x1 = int(max(0, cx - 3 * p)), int(min(W, cx + 3 * p))
            y0, y1 = int(max(0, cy - 1.2 * p)), int(min(H, cy + 1.2 * p))
            crop = im[y0:y1, x0:x1].copy()
            sc = 700 / max(1, crop.shape[1])
            crop = cv2.resize(crop, (700, max(1, int(crop.shape[0] * sc))), interpolation=cv2.INTER_CUBIC)
            r = [int((bx[0] - x0) * sc) - 3, int((bx[1] - y0) * sc) - 3, int((bx[2] - x0) * sc) + 3, int((bx[3] - y0) * sc) + 3]
            cv2.rectangle(crop, (r[0], r[1]), (r[2], r[3]), (230, 0, 0), 2)
            pid = f"m{s // 8 + 1:02d}-{j + 1}"
            lab = np.full((34, 700, 3), 255, np.uint8)
            cv2.putText(lab, f"#{j + 1}", (6, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2, cv2.LINE_AA)
            panel = np.concatenate([lab, crop], 0)
            pad = np.full((12, 700, 3), 255, np.uint8)
            panels += [panel, pad]
            rec = {k: m[k] for k in ("page", "line", "t", "conf", "tercile", "trace", "seen_in_training")}
            key.append(dict(id=pid, spot=m["id"], **rec))
        sheet = np.concatenate(panels, 0)
        cv2.imwrite(str(OUTD / f"m_{s // 8 + 1:02d}.jpg"), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
    L.dump(L.RES / "missed_key.json", dict(note="sheet panel -> candidate (kept from labellers)", items=key), indent=None)
    L.log("1170_missed", f"rendered {len(key)} panels on {math.ceil(len(key) / 8)} sheets (pool {len(M)})")


def score():
    key = {k["id"]: k for k in json.loads((L.RES / "missed_key.json").read_text())["items"]}
    ans = {}
    for f in sorted((L.RES / "gold" / "raw").glob("MISSED*.json")):
        for a in json.loads(f.read_text()):
            ans[a["id"]] = str(a.get("answer", "u")).lower()[:1]
    res = {}
    for name, sel in (("all", lambda k: True), ("tercile_low", lambda k: k["tercile"] == 0),
                      ("tercile_mid", lambda k: k["tercile"] == 1), ("tercile_high", lambda k: k["tercile"] == 2),
                      ("not_seen_in_training", lambda k: not k["seen_in_training"])):
        ids = [i for i, k in key.items() if sel(k) and i in ans]
        y = sum(ans[i] == "y" for i in ids)
        n = sum(ans[i] == "n" for i in ids)
        u = sum(ans[i] not in ("y", "n") for i in ids)
        res[name] = dict(y=y, n=n, u=u, precision=round(y / max(1, y + n), 3), ci=wilson(y, y + n))
    pool = json.loads((L.DATA / "missed_symbols.json").read_text())["n"]
    res["pool"] = pool
    res["expected_real"] = round(pool * res["all"]["precision"])
    L.dump(L.RES / "missed_eval.json", res, indent=1)
    L.log("1170_missed", json.dumps(res))


if __name__ == "__main__":
    {"render": render, "score": score}[sys.argv[1]]()
