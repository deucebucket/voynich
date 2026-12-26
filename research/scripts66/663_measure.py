# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 66: per-figure measures (PREREG66 section 2).
Water colour in the figure window (round-24 classifier), hops/height from the pass-1 networks, items from the
blind tile tags (pass 1), secondary items from data56 + Owner's workshop notes (read-only).
Writes results66/figures.json, var/round66/win/<page>.npz (window pixel arrays for the controls),
results66/page_profiles.json (fading descriptive, PREREG66 section 4c)."""
import sys, json, sqlite3, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts24"))
from lib66 import *
import paintlib24 as P

MIN_WATER = 150
ITEM_WORDS = ("headscarf", "crown", "cross", "ring", "cup", "jar", "wheat", "lyre", "instrument")


def items_from_tag(t):
    if t is None:
        return None, None
    hw = t.get("headwear")
    held = [x for x in t.get("held", []) if x != "unclear"]
    wo = t.get("worn_other", [])
    hb = None if hw in (None, "unclear") else int(hw != "none")
    n = (hb or 0) + len(held) + len(wo)
    if "unclear" in t.get("held", []) and hb is None:
        n = None
    return hb, n


def owner_notes():
    c = sqlite3.connect(f"file:{BASE / 'var/workshop.db'}?mode=ro", uri=True)
    out = []
    for pid, page, region, body, tags in c.execute("select id,page,region,body,tags from annotations where author='owner'"):
        try:
            sh = json.loads(region)["shape"]
        except Exception:
            continue
        x, y = (sh["x"] + sh.get("w", 0) / 2, sh["y"] + sh.get("h", 0) / 2)
        words = (body + " " + tags).lower()
        out.append(dict(id=pid, page=page, x=x, y=y, items=[w for w in ITEM_WORDS if w in words]))
    return out


def window_px(box, shape):
    H, W = shape
    w, h = box[2] - box[0], box[3] - box[1]
    x0, x1 = max(0, box[0] - 0.25 * w), min(1, box[2] + 0.25 * w)
    y0, y1 = max(0, box[1] - 0.25 * h), min(1, box[3] + 0.25 * h)
    return int(x0 * W), int(y0 * H), int(np.ceil(x1 * W)), int(np.ceil(y1 * H))


def colour(cls, hue, dL, C):
    water = (cls == P.GREEN) | (cls == P.BLUE)
    n = int(water.sum())
    if n < MIN_WATER:
        return dict(n_water=n, hue=None, blue_share=None, darkness=None, chroma=None)
    return dict(n_water=n, hue=float(hue[water].mean()), blue_share=float((cls == P.BLUE).sum() / n),
                darkness=float(-dL[water].mean()), chroma=float(C[water].mean()))


def kappa_bin(a, b):
    a, b = np.array(a), np.array(b)
    po = np.mean(a == b)
    cats = sorted(set(a) | set(b))
    pe = sum(np.mean(a == c) * np.mean(b == c) for c in cats)
    return float((po - pe) / (1 - pe)) if pe < 1 else float("nan"), float(1 - po)


def kappas():
    """pass-1 vs pass-2 tile tags on the seeded 20% (PREREG66 section 2)."""
    from scipy.stats import spearmanr
    t1 = json.load(open(D66 / "tags_pass1.json")); t2 = json.load(open(D66 / "tags_pass2.json"))
    codes = [c for c in json.load(open(D66 / "tiles_pass2_codes.json"))["codes"] if c in t1 and c in t2]
    out = dict(n=len(codes))
    full = [(t1[c]["headwear"], t2[c]["headwear"]) for c in codes]
    k, d = kappa_bin(*zip(*full)); out["headwear_full"] = dict(kappa=k, disagreement=d, n=len(full))
    hb = [(items_from_tag(t1[c])[0], items_from_tag(t2[c])[0]) for c in codes]
    hb = [x for x in hb if None not in x]
    k, d = kappa_bin(*zip(*hb)); out["headwear_binary"] = dict(kappa=k, disagreement=d, n=len(hb))
    ah = [(int(bool([x for x in t1[c]["held"] if x != "unclear"])), int(bool([x for x in t2[c]["held"] if x != "unclear"]))) for c in codes
          if "unclear" not in t1[c]["held"] and "unclear" not in t2[c]["held"]]
    k, d = kappa_bin(*zip(*ah)); out["any_held"] = dict(kappa=k, disagreement=d, n=len(ah))
    it = [(items_from_tag(t1[c])[1], items_from_tag(t2[c])[1]) for c in codes]
    it = [x for x in it if None not in x]
    a, b = zip(*it)
    out["items"] = dict(spearman=float(spearmanr(a, b).correlation), disagreement=float(np.mean(np.array(a) != np.array(b))), n=len(it))
    out["flag"] = {k_: ("unreliable" if out[k_]["kappa"] < 0.4 else "moderate" if out[k_]["kappa"] < 0.6 else "ok")
                   for k_ in ("headwear_full", "headwear_binary", "any_held")}
    json.dump(out, open(R66 / "kappa.json", "w"), indent=1)
    print("kappa", out)


def main():
    kappas()
    (VAR / "win").mkdir(parents=True, exist_ok=True)
    tags1 = json.load(open(D66 / "tags_pass1.json"))
    key = json.load(open(D66 / "tiles_key.json"))
    tag_of = {(v["page"], v["figure"]): tags1.get(k) for k, v in key.items()}
    code_of = {(v["page"], v["figure"]): k for k, v in key.items()}
    d56 = [e for e in json.load(open(BASE / "data56/objects/index.json"))["entries"]
           if e["section"] == "bath" and e["type"] in ("worn_item", "held_object")]
    jn = owner_notes()
    figs, prof = [], {}
    for p in PAGES:
        net = load_net(p)
        h, roots, iso = hops(net)
        r = P.classify(P.load_rgb(image_for(p)))
        cls, hue, dL, C, mask = r["cls"], r["hue"], r["dL"], r["C"], r["mask"]
        # page-wide row profile of water pixels (fading descriptive)
        water = (cls == P.GREEN) | (cls == P.BLUE)
        rows = np.flatnonzero(mask.any(1)); r0, r1 = rows.min(), rows.max()
        thirds = {}
        for k, (a, b) in enumerate([(0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1)]):
            sl = slice(int(r0 + a * (r1 - r0)), int(r0 + b * (r1 - r0)))
            wm = water[sl]
            thirds[["top", "middle", "bottom"][k]] = None if wm.sum() < 500 else dict(
                n=int(wm.sum()), hue=float(hue[sl][wm].mean()), blue_share=float((cls[sl] == P.BLUE)[wm].mean()),
                darkness=float(-dL[sl][wm].mean()), chroma=float(C[sl][wm].mean()))
        prof[p] = thirds
        store = {}
        for f in net["figures"]:
            x0, y0, x1, y1 = window_px(f["box"], cls.shape)
            sl = (slice(y0, y1), slice(x0, x1))
            store[f["id"]] = np.stack([cls[sl].astype(np.float32), hue[sl], dL[sl], C[sl]])
            col = colour(cls[sl], hue[sl], dL[sl], C[sl])
            hb, n_items = items_from_tag(tag_of.get((p, f["id"])))
            # secondary: data56 + Owner
            fb = f["box"]
            linked = []
            for e in d56:
                if e["page"] != p:
                    continue
                bx = e["bbox"]; cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
                if (e.get("holder_bbox") and iou(e["holder_bbox"], fb) >= 0.3) or (fb[0] <= cx <= fb[2] and fb[1] <= cy <= fb[3]):
                    linked.append(e["id"])
            jl = [j for j in jn if j["page"] == p and j["items"] and fb[0] <= j["x"] <= fb[2] and fb[1] <= j["y"] <= fb[3]]
            d56_worn = [i for i in linked if next(e for e in d56 if e["id"] == i)["type"] == "worn_item"]
            node = f["node"]
            figs.append(dict(page=p, figure=f["id"], code=code_of.get((p, f["id"])), node=node,
                             node_type=next((n["type"] for n in net["nodes"] if n["id"] == node), "none"),
                             hops=h.get(node) if node != "none" else None, isolated=node in iso,
                             height=float(f["body"][1]), box=f["box"], **col,
                             headwear=hb, items=n_items, tag=tag_of.get((p, f["id"])),
                             d56_linked=linked, d56_headwear=int(bool(d56_worn)),
                             owner_notes=[j["id"] for j in jl],
                             items_secondary=len(linked) + sum(len(j["items"]) for j in jl)))
        np.savez_compressed(VAR / "win" / f"{p}.npz", **store)
        print(p, len(net["figures"]), flush=True)
    R66.mkdir(exist_ok=True)
    json.dump(figs, open(R66 / "figures.json", "w"), indent=1)
    json.dump(prof, open(R66 / "page_profiles.json", "w"), indent=1)


if __name__ == "__main__":
    main()
