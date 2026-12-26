#!/usr/bin/env python3
"""Round 92 step 4 (PREREG92 section 8): f57v ring signs vs the core masters over 144 transforms, in the strip frame
(upright along the ring) and the page frame (strip crop turned clockwise by rotation_cw_deg).  Writes results92/ring.json."""
import json, sys
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib92 as L

CORE = ["a", "c", "d", "e", "f", "g", "h", "i", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "v", "x", "y",
        "lig_ch", "lig_sh", "lig_cth", "lig_ckh", "lig_cph", "lig_cfh"]


def turn_cw(src, deg):
    R = cv2.getRotationMatrix2D((src.shape[1] / 2 - 0.5, src.shape[0] / 2 - 0.5), -deg, 1.0)
    return L.prep(cv2.warpAffine(src, R, src.shape[::-1], flags=cv2.INTER_LINEAR, borderValue=0) > 110)


def main():
    L.metric()
    pos = json.loads((L.BASE / "results26/f57v_symbols/positions.json").read_text())["positions"]
    z = np.load(L.BASE / "results26/f57v_symbols/crops.npz")
    vm = {g["name"]: g for g in L.voynich_masters()}
    out = dict(meta=dict(note="PREREG92 sec. 8. D one-directional: transformed ring crop vs upright core master. predicted page turn = rotation_cw_deg "
                              "(the ccw turn that brings the page appearance upright)"), signs=[])
    for fast in (False, True):
        up = [L.Shape(L.transform(L.fast_src(L.prep(vm[c]["mask"])) if fast else L.prep(vm[c]["mask"]), 0)) for c in CORE]
        for p in pos:
            k = p["id"] + "|m"
            if k not in z.files: continue
            m = z[k] > 0
            if m.sum() < 15: continue
            s_strip = L.prep(m)
            s_page = turn_cw(s_strip, p["rotation_cw_deg"]) if p["rotation_cw_deg"] else s_strip
            row = dict(id=p["id"], code=p["code"], ring=p["ring_line"], rotation_cw_deg=p["rotation_cw_deg"], rendering="fast_hand" if fast else "clean")
            for frame, src in (("strip", s_strip), ("page", s_page)):
                if fast: src = L.fast_src(src)
                D = L.cross([L.shapes_all_transforms(src)], up)[0]          # (NT, nCore)
                b_id = int(D[0].argmin()); d_id = float(D[0].min())
                Dal = np.where(L.ALLOWED[:, None], D, np.inf)
                t, b = np.unravel_index(int(np.argmin(Dal)), Dal.shape)
                ta, bb = np.unravel_index(int(np.argmin(D)), D.shape)
                mm, ang = L.TRANSFORMS[ta]
                row[frame] = dict(best_upright=L.label(CORE[b_id]), D_upright=round(d_id, 3),
                                  best_any=L.label(CORE[bb]), any_transform=("mirror+rot%d" % ang if mm else "rot%d" % ang), D_any=round(float(D[ta, bb]), 3),
                                  best_allowed=L.label(CORE[b]), allowed_transform=("mirror+rot%d" % L.TRANSFORMS[t][1] if L.TRANSFORMS[t][0] else "rot%d" % L.TRANSFORMS[t][1]),
                                  D_allowed=round(float(Dal[t, b]), 3), ratio_allowed_vs_upright=round(float(Dal[t, b]) / d_id, 3))
                if frame == "page" and p["rotation_cw_deg"]:
                    pred = round(p["rotation_cw_deg"]) % 360
                    # best transform for the transcribed code's master, if it is in the core
                    code = {"ch": "lig_ch"}.get(p["code"], p["code"])
                    if code in CORE:
                        j = CORE.index(code); tj = int(D[:, j].argmin()); mj, aj = L.TRANSFORMS[tj]
                        row[frame]["own_code_turn"] = ("mirror+rot%d" % aj if mj else "rot%d" % aj)
                        row[frame]["own_code_turn_error_deg"] = None if mj else int(min(abs(aj - pred), 360 - abs(aj - pred)))
                    row[frame]["predicted_turn"] = "rot%d" % pred
            row["ring_only_rotation_candidate"] = bool(row["strip"]["ratio_allowed_vs_upright"] <= L.RATIO)
            out["signs"].append(row)
    s = [r for r in out["signs"] if r["rendering"] == "clean"]
    out["summary_clean"] = dict(n=len(s), ring_only_candidates=[(r["id"], r["code"], r["strip"]["best_allowed"], r["strip"]["allowed_transform"], r["strip"]["ratio_allowed_vs_upright"]) for r in s if r["ring_only_rotation_candidate"]],
                                page_turn_errors=[r["page"].get("own_code_turn_error_deg") for r in s if r["page"].get("own_code_turn_error_deg") is not None])
    sf = [r for r in out["signs"] if r["rendering"] == "fast_hand"]
    out["summary_fast_hand"] = dict(n=len(sf), ring_only_candidates=[(r["id"], r["code"], r["strip"]["best_allowed"], r["strip"]["allowed_transform"], r["strip"]["ratio_allowed_vs_upright"]) for r in sf if r["ring_only_rotation_candidate"]])
    (L.OUT / "ring.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out["summary_clean"], indent=0)[:3000]); print(out["summary_fast_hand"])


if __name__ == "__main__":
    main()
