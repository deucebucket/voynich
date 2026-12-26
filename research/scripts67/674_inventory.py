#!/usr/bin/env python3
"""Round 67 Test 3: descriptive inventory (no test, no identification).

  python3 674_inventory.py -> results67/inventory.json
"""
import json
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import lib67 as G  # noqa: E402

SHAPE = ["bulge", "bulb", "bag", "flask", "lobe", "horn", "branch", "coil", "tube", "funnel", "ring"]


def main():
    idx = json.load(open(G.BASE / "data56" / "objects" / "index.json"))
    bath = [e for e in idx["entries"] if e["section"] == "bath"]
    out = {"bath_by_type": dict(Counter(e["type"] for e in bath)),
           "bath_by_type_subtype": {f"{k[0]}/{k[1]}": v for k, v in
                                    Counter((e["type"], e.get("subtype") or "-") for e in bath).most_common()}}
    kw = defaultdict(list)
    for e in bath:
        if e["type"] not in ("tube_pipe", "other_object", "held_object", "container"):
            continue
        d = (e.get("description") or "").lower()
        for w in SHAPE:
            if re.search(r"\b" + w, d):
                kw[w].append({"id": e["id"], "page": e["page"], "type": e["type"], "bbox": e["bbox"],
                              "description": e["description"]})
    out["shape_word_counts"] = {w: len(kw[w]) for w in SHAPE}
    out["shape_word_entries"] = kw
    out["f76v_entries"] = [{"id": e["id"], "type": e["type"], "subtype": e.get("subtype"), "colour": e["colour"],
                            "description": e["description"], "bbox": e["bbox"]} for e in bath if e["page"] == "f76v"]
    # sex-characteristic tags from the blind tiles
    key = json.load(open(G.DATA / "tile_key.json"))["pass1"]
    figs = {f["fid"]: f for f in G.figures()}
    tags = {}
    for line in open(G.DATA / "tags_pass1.txt"):
        m = re.match(r"([A-Z]{4}):\s*(.*)", line.split("#")[0].strip())
        if m:
            tags[key[m.group(1)]] = dict(x.split("=", 1) for x in m.group(2).split())
    tab = {}
    for sec in ("bath", "zodiac"):
        tab[sec] = {k: dict(Counter(t[k] for f, t in tags.items() if figs[f]["section"] == sec))
                    for k in ("breasts", "male_genitalia", "pelvis", "chest")}
    out["sex_characteristic_tags"] = tab
    out["both_drawn"] = [{"fid": f, "page": figs[f]["page"], "ring": figs[f].get("ring"), "pos": figs[f].get("pos")}
                         for f, t in tags.items() if t["breasts"] == "drawn" and t["male_genitalia"] == "drawn"]
    out["male_drawn"] = [f for f, t in tags.items() if t["male_genitalia"] == "drawn"]
    out["no_breasts_chest_visible"] = [{"fid": f, "page": figs[f]["page"]} for f, t in tags.items()
                                       if t["breasts"] == "not_drawn"]
    json.dump(out, open(G.RES / "inventory.json", "w"), indent=1)
    print(out["bath_by_type"], out["shape_word_counts"], tab, len(out["male_drawn"]))


if __name__ == "__main__":
    main()
