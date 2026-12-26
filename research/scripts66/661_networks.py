"""Round 66: validate pass-1 networks, hop distances, overlays, blind-page draw and agreement.
  python3 scripts66/661_networks.py            # validate + hops + overlays + blind page draw
  python3 scripts66/661_networks.py --agree    # agreement with network_blind_<page>.json (after the blind pass)
PREREG66 section 1."""
import sys, json
import numpy as np
from collections import Counter
from PIL import Image, ImageDraw
from scipy.stats import spearmanr
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from lib66 import *

COL = {"pool": (0, 160, 255), "vessel": (0, 200, 200), "source": (255, 0, 255), "offpage": (128, 0, 128),
       "outlet": (255, 128, 0), "junction": (120, 120, 120)}


def overlay(page, net, h, path):
    im = Image.open(image_for(page)).convert("RGB")
    W, H = im.size
    im = im.resize((W // 3, H // 3)); W3, H3 = im.size
    d = ImageDraw.Draw(im)
    P = lambda p: (p[0] * W3, p[1] * H3)
    nodes = {n["id"]: n for n in net["nodes"]}
    for e in net["edges"]:
        a, b = P(e["pa"]), P(e["pb"])
        d.line([a, b], fill=(255, 0, 0) if e.get("from") else (150, 150, 150), width=3)
        if e.get("from"):
            src, dst = (a, b) if e["from"] == e["a"] else (b, a)
            v = np.array(dst) - np.array(src); v = v / (np.linalg.norm(v) + 1e-9)
            tip = np.array(dst); l = tip - 14 * v
            n_ = np.array([-v[1], v[0]])
            d.polygon([tuple(tip), tuple(l + 6 * n_), tuple(l - 6 * n_)], fill=(255, 0, 0))
    for n in net["nodes"]:
        b = node_box(n)
        if n.get("outline"):
            d.line([P(p) for p in n["outline"] + [n["outline"][0]]], fill=COL[n["type"]], width=2)
        else:
            d.rectangle([P(b[:2]), P(b[2:])], outline=COL[n["type"]], width=2)
        d.text(P(b[:2]), f"{n['id']} {n['type'][:4]} h{h.get(n['id'])}", fill=(0, 0, 0))
    for f in net["figures"]:
        b = f["box"]
        d.rectangle([P(b[:2]), P(b[2:])], outline=(0, 150, 0), width=1)
        d.text(P(f["head"]), f"{f['id']}:{f['node']}", fill=(0, 110, 0))
    im.save(path, quality=85)


def main():
    (VAR / "overlay").mkdir(parents=True, exist_ok=True)
    R66.mkdir(exist_ok=True)
    summ, with_edges = {}, []
    for p in PAGES:
        net = load_net(p)
        if net is None:
            print("MISSING", p); continue
        errs = validate(net)
        h, roots, iso = hops(net)
        overlay(p, net, h, VAR / "overlay" / f"{p}.jpg")
        figs = net["figures"]
        fh = [h.get(f["node"]) if f["node"] != "none" else None for f in figs]
        summ[p] = dict(nodes=dict(Counter(n["type"] for n in net["nodes"])), edges=len(net["edges"]),
                       rules=dict(Counter(e.get("rule") for e in net["edges"])), figures=len(figs),
                       figures_in_water=sum(f["node"] != "none" for f in figs),
                       figure_hop_values=sorted(set(x for x in fh if x is not None)), roots=sorted(roots),
                       isolated=sorted(iso), errors=errs)
        if net["edges"]:
            with_edges.append(p)
        print(p, summ[p])
    rng = np.random.default_rng(6601)
    blind = sorted(rng.choice(sorted(with_edges), size=4, replace=False).tolist())
    json.dump(dict(pages=summ, pages_with_edges=with_edges, blind_pages_seed6601=blind), open(R66 / "networks_summary.json", "w"), indent=1)
    print("blind pages:", blind)


def match_nodes(n1, n2):
    """greedy: boxed nodes by IoU >= 0.3, point nodes by centre distance <= 0.04."""
    pairs = []
    for a in n1:
        for b in n2:
            if a["type"] in BOXED and b["type"] in BOXED:
                s = iou(node_box(a), node_box(b))
                if s >= 0.3:
                    pairs.append((s, a["id"], b["id"]))
            elif a["type"] not in BOXED and b["type"] not in BOXED:
                ca, cb = centre(a), centre(b)
                dd = np.hypot(ca[0] - cb[0], ca[1] - cb[1])
                if dd <= 0.04:
                    pairs.append((1 - dd / 0.04 * 0.7, a["id"], b["id"]))
    pairs.sort(reverse=True)
    m, used1, used2 = {}, set(), set()
    for s, a, b in pairs:
        if a not in used1 and b not in used2:
            m[a] = b; used1.add(a); used2.add(b)
    return m


def contracted(net, keep):
    """pairs of kept nodes joined by a path whose interior nodes are not kept; direction label per pair."""
    adj = {n["id"]: [] for n in net["nodes"]}
    for e in net["edges"]:
        fr = e.get("from")
        adj[e["a"]].append((e["b"], None if fr is None else (fr == e["a"])))
        adj[e["b"]].append((e["a"], None if fr is None else (fr == e["b"])))
    res = {}
    for s in keep:
        # BFS through non-kept nodes; track whether a fully forward (s->t) or backward path exists
        for want in ("any", "fwd", "bwd"):
            seen = {s}; st = [s]
            while st:
                u = st.pop()
                for v, forward in adj[u]:
                    ok = want == "any" or forward is None or (forward if want == "fwd" else not forward)
                    if not ok or v in seen:
                        continue
                    seen.add(v)
                    if v in keep:
                        key = tuple(sorted((s, v)))
                        r = res.setdefault(key, set())
                        r.add(want if want == "any" else (("fwd" if s == key[0] else "bwd") if want == "fwd" else ("bwd" if s == key[0] else "fwd")))
                    else:
                        st.append(v)
    out = {}
    for k, r in res.items():
        f, b = "fwd" in r, "bwd" in r
        out[k] = "both" if f and b else "fwd" if f else "bwd" if b else "none"
    return out


def agree():
    summ = json.load(open(R66 / "networks_summary.json"))
    res, all1, all2 = {}, [], []
    for p in summ["blind_pages_seed6601"]:
        n1, n2 = load_net(p), load_net(p, "network_blind")
        if n2 is None:
            print("missing blind", p); continue
        m = match_nodes(n1["nodes"], n2["nodes"])
        w1 = [n for n in n1["nodes"] if n["type"] in ("pool", "vessel")]
        w2 = [n for n in n2["nodes"] if n["type"] in ("pool", "vessel")]
        mw = [a["id"] for a in w1 if a["id"] in m and m[a["id"]] in {b["id"] for b in w2}]
        c1 = contracted(n1, set(m))
        inv = {v: k for k, v in m.items()}
        c2 = contracted(n2, set(m.values()))
        c2m = {}
        for (a, b), lab in c2.items():
            A, B = inv[a], inv[b]
            key = tuple(sorted((A, B)))
            if key != (A, B):
                lab = {"fwd": "bwd", "bwd": "fwd"}.get(lab, lab)
            c2m[key] = lab
        s1, s2 = set(c1), set(c2m)
        both = s1 & s2
        f1 = 2 * len(both) / (len(s1) + len(s2)) if (s1 or s2) else 1.0
        dir_agree = np.mean([c1[k] == c2m[k] for k in both]) if both else float("nan")
        h1, _, _ = hops(n1); h2, _, _ = hops(n2)
        fa, fb = [], []
        for f in n1["figures"]:
            if f["node"] == "none" or h1.get(f["node"]) is None:
                continue
            x, y = f["body"]
            q = containing_water(n2, x, y) or m.get(f["node"])
            if q is None or h2.get(q) is None:
                continue
            fa.append(h1[f["node"]]); fb.append(h2[q])
        rho = spearmanr(fa, fb).correlation if len(set(fa)) > 1 and len(set(fb)) > 1 else float("nan")
        all1 += fa; all2 += fb
        res[p] = dict(pass1_water_nodes=len(w1), pass2_water_nodes=len(w2), water_matched=len(mw),
                      water_recall=len(mw) / max(len(w1), 1), water_precision=len(mw) / max(len(w2), 1),
                      nodes_matched_all=len(m), joined_pairs_pass1=len(s1), joined_pairs_pass2=len(s2), joined_both=len(both),
                      edge_f1=f1, direction_agreement=dir_agree, direction_n=len(both),
                      figures_compared=len(fa), figures_pass1=len(n1["figures"]), figures_pass2=len(n2["figures"]),
                      hop_spearman_page=rho, hop_exact=float(np.mean(np.array(fa) == np.array(fb))) if fa else float("nan"))
        print(p, res[p])
    pooled = spearmanr(all1, all2).correlation if len(all1) > 2 else float("nan")
    dirs = [(r["direction_agreement"], r["direction_n"]) for r in res.values() if r["direction_n"]]
    dir_pooled = sum(a * n for a, n in dirs) / sum(n for _, n in dirs) if dirs else float("nan")
    gate = dict(hop_spearman_pooled=pooled, direction_agreement_pooled=dir_pooled,
                reliable=bool(pooled >= 0.6 and dir_pooled >= 0.7))
    print(gate)
    json.dump(dict(pages=res, gate=gate, rule="unreliable if hop Spearman < 0.6 or direction agreement < 0.7 (PREREG66)"),
              open(R66 / "agreement.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    agree() if "--agree" in sys.argv else main()
