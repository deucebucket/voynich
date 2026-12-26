"""Round 160a step 1 (with Addendum A1/A2 in lib160a): pool-level segmentation, validation gates V1/V2, overlays for the V3 eye check.
  python3 scripts160a/1601_segment.py
Writes results160a/work/units_<page>.npz (gitignored pixel cache), results160a/segmentation_160a.json (no colour values),
results160a/overlays/<page>.png."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib160a import *  # noqa
from multiprocessing import Pool

OV = R160 / "overlays"
TINTS = [(255, 0, 255), (255, 200, 0), (0, 230, 255), (255, 60, 60), (120, 255, 60), (160, 90, 255), (255, 140, 0), (0, 120, 255)]


def overlay(page, r, units, net):
    img = r["small"].copy()
    H, W = img.shape[:2]
    over = img.copy()
    for k, u in enumerate(sorted(units, key=lambda u: u["id"])):
        col = np.array(TINTS[k % len(TINTS)], np.uint8)
        over[u["wmask"]] = (0.35 * over[u["wmask"]] + 0.65 * col).astype(np.uint8)
        cnts, _ = cv2.findContours(u["region"].astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(over, cnts, -1, tuple(int(c) for c in col), 3)
        ys, xs = np.nonzero(u["region"])
        if len(xs):
            cx, cy = int(xs.mean()), int(ys.mean())
            lab = f"{u['id']}{'p' if u['type'] == 'pool' else 'v'}{'' if u['n_water'] >= MIN_WATER else '*'}"
            cv2.putText(over, lab, (cx - 20, cy), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 0), 6)
            cv2.putText(over, lab, (cx - 20, cy), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 2)
    both = np.concatenate([img, over], 1)
    s = 1400 / both.shape[1]
    both = cv2.resize(both, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(OV / f"{page}.png"), cv2.cvtColor(both, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 9])


def do_page(page):
    net = lib66.load_net(page)
    r = classify_page(page)
    units = units_from(net, r)
    save_units(page, units)
    overlay(page, r, units, net)
    out = dict(page=page, units=[dict(id=u["id"], type=u["type"], hops=u["hops"], height=u["height"], region_px=u["region_px"],
                                      n_water=u["n_water"], measured=u["n_water"] >= MIN_WATER) for u in units])
    blind = lib66.load_net(page, "network_blind")
    if blind is not None:
        bu = units_from(blind, r)
        v2 = []
        for u in units:
            if u["n_water"] < MIN_WATER:
                continue
            best = (0.0, None, None)
            for b in bu:
                inter = int((u["wmask"] & b["wmask"]).sum()); uni = int((u["wmask"] | b["wmask"]).sum())
                iou = inter / uni if uni else 0.0
                if iou > best[0]:
                    best = (iou, b["id"], b)
            row = dict(id=u["id"], iou=best[0], blind_id=best[1])
            if best[2] is not None and best[2].get("hue") is not None and u.get("hue") is not None:
                row.update(abs_dhue=abs(u["hue"] - best[2]["hue"]), abs_ddark=abs(u["darkness"] - best[2]["darkness"]))
            v2.append(row)
        out["v2"] = v2
        out["blind_units"] = [dict(id=b["id"], type=b["type"], n_water=b["n_water"]) for b in bu]
    out["chain_pairs"] = chain_pairs(net, {u["id"] for u in units})
    return out


def main():
    R160.mkdir(exist_ok=True); OV.mkdir(exist_ok=True)
    with Pool(6) as pool:
        rows = pool.map(do_page, PAGES)
    allu = [u for r in rows for u in r["units"]]
    meas = [u for u in allu if u["measured"]]
    # eligible pages for T1 (hops) and T3 (height) before eye check
    def elig(key):
        n = 0
        for r in rows:
            v = [u[key] for u in r["units"] if u["measured"] and u[key] is not None]
            n += int(len(v) >= 2 and len(set(v)) >= 2)
        return n
    v1 = dict(n_nodes=len(allu), n_measured=len(meas), frac_measured=len(meas) / len(allu),
              eligible_pages_hops=elig("hops"), eligible_pages_height=elig("height"))
    v1["pass"] = bool(v1["frac_measured"] >= 0.70 and v1["eligible_pages_hops"] >= 10 and v1["eligible_pages_height"] >= 10)
    v2rows = [x for r in rows for x in r.get("v2", [])]
    ious = np.array([x["iou"] for x in v2rows])
    v2 = dict(n_units=len(v2rows), frac_iou_ge_0_5=float((ious >= 0.5).mean()), median_iou=float(np.median(ious)),
              median_abs_dhue_matched=float(np.median([x["abs_dhue"] for x in v2rows if "abs_dhue" in x and x["iou"] >= 0.5])),
              median_abs_ddark_matched=float(np.median([x["abs_ddark"] for x in v2rows if "abs_ddark" in x and x["iou"] >= 0.5])))
    v2["pass"] = bool(v2["frac_iou_ge_0_5"] >= 0.75 and v2["median_iou"] >= 0.6)
    out = dict(prereg="scripts160a/PREREG160A_R24B_POOL_LEVEL_REPAIR.md", V1=v1, V2=v2, pages=rows)
    json.dump(out, open(R160 / "segmentation_160a.json", "w"), indent=1, default=float)
    print(json.dumps(dict(V1=v1, V2=v2), indent=1))
    for r in rows:
        print(r["page"], [(u["id"], u["type"][0], u["hops"], u["n_water"]) for u in r["units"]], "chains", r["chain_pairs"])


if __name__ == "__main__":
    main()
