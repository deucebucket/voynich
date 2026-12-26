"""Round 69: groups per page and blind agreement (PREREG69 section 1).
-> results69/groups.json, results69/agreement.json."""
import json
from collections import defaultdict
import lib69
from lib69 import PAGES, R69, D69, VAR


def main():
    R69.mkdir(exist_ok=True)
    F = lib69.figures()
    groups = defaultdict(list)
    for f in F:
        g = lib69.gid(f)
        if g:
            groups[g].append(f["figure"])
    out = {"rule": "figures sharing one round-66 pass-1 pool or vessel node; node none/outlet -> no group",
           "n_figures": len(F), "n_grouped": sum(len(v) for v in groups.values()),
           "n_groups": len(groups), "groups": {}}
    for g, figs in groups.items():
        p, n = g.split(":")
        node = next(x for x in lib69.lib66.load_net(p)["nodes"] if x["id"] == n)
        out["groups"][g] = {"page": p, "node": n, "node_type": node["type"], "figures": figs, "size": len(figs)}
    per = {p: sorted(v["size"] for v in out["groups"].values() if v["page"] == p)[::-1] for p in PAGES}
    out["per_page_sizes"] = per
    out["pages_with_2plus_groups"] = [p for p in PAGES if len(per[p]) >= 2]
    json.dump(out, open(R69 / "groups.json", "w"), indent=1)
    print("groups", len(groups), "grouped figs", out["n_grouped"])

    # blind reader
    key = json.load(open(VAR / "blind_key.json"))
    agr = {"blind_reader": {}, "round66_blind_networks": {}}
    num = den = 0
    for p in key["pages"]:
        fp = D69 / f"groups_blind_{p}.json"
        if not fp.exists():
            agr["blind_reader"][p] = "missing"; continue
        b = json.load(open(fp))
        lab2 = {}
        for i, gr in enumerate(b["groups"]):
            for n in gr["figures"]:
                lab2[key["key"][p][str(n)]] = f"g{i}"
        figs = [f for f in F if f["page"] == p and lib69.gid(f)]
        a1 = [lib69.gid(f) for f in figs]; a2 = [lab2.get(f["figure"], "missing:" + f["figure"]) for f in figs]
        r = lib69.ari(a1, a2)
        exact = sum(1 for i in range(len(a1)) for j in range(i + 1, len(a1)) if (a1[i] == a1[j]) == (a2[i] == a2[j]))
        npairs = len(a1) * (len(a1) - 1) // 2
        agr["blind_reader"][p] = {"n": len(figs), "ari": r, "pair_agreement": exact / npairs if npairs else None,
                                  "pass1_sizes": sorted([a1.count(x) for x in set(a1)], reverse=True),
                                  "blind_sizes": sorted([a2.count(x) for x in set(a2)], reverse=True)}
        num += r * len(figs); den += len(figs)
    agr["blind_reader_mean_ari"] = num / den if den else None
    agr["gate"] = 0.6
    agr["groups_reliable"] = (num / den >= 0.6) if den else None
    # round-66 blind networks
    for p in ["f77r", "f79v", "f80v", "f82v"]:
        nb = lib69.lib66.load_net(p, "network_blind")
        figs = [f for f in F if f["page"] == p and lib69.gid(f)]
        x, y = zip(*[((f["box"][0] + f["box"][2]) / 2, (f["box"][1] + f["box"][3]) / 2) for f in figs]) if figs else ((), ())
        a1, a2 = [], []
        for f in figs:
            net = lib69.lib66.load_net(p)
            body = next(z for z in net["figures"] if z["id"] == f["figure"])["body"]
            w = lib69.lib66.containing_water(nb, *body)
            a1.append(lib69.gid(f)); a2.append(w or "none:" + f["figure"])
        agr["round66_blind_networks"][p] = {"n": len(figs), "ari": lib69.ari(a1, a2)}
    json.dump(agr, open(R69 / "agreement.json", "w"), indent=1)
    print(json.dumps(agr, indent=1))


if __name__ == "__main__":
    main()
