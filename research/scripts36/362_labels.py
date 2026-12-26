#!/usr/bin/env python3
"""Round 36 T3: do label words recur in the text of their own page beyond a
shuffled-label null (prereg scripts36/PREREG36_STRUCTURE_FINDER.md)?
Positive control: simulated register with labels drawn from the names used on the page.
Negative control: the same with labels drawn from the whole name list (no page link).
Writes results36/t3_labels.json."""
import sys, pathlib, random, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common36 as C

LABEL_SECTIONS = ["biological", "pharmaceutical", "zodiac", "cosmological",
                  "astronomical", "text_only", "herbal"]


def voynich_labels():
    va = C.voynich_all()
    labels = collections.defaultdict(list)
    text = collections.defaultdict(list)
    order = collections.defaultdict(list)
    for t in va:
        se = t["se"]
        if t["pg"] not in order[se]:
            order[se].append(t["pg"])
        if t["lt"] == "label":
            labels[se].append((t["pg"], t["w"]))
        else:
            text[t["pg"]].append(t["w"])
    return labels, text, order


def main():
    corp = C.corpora()
    names, page_names = C._CACHE["sim_meta"]
    labels, text, order = voynich_labels()
    out = {"voynich": {}, "sim_pos": {}, "sim_neg": {}}
    voy = corp["voynich"]
    for se in LABEL_SECTIONS:
        lines = C.to_lines([t for t in voy if t["se"] == se])
        r = C.t3(labels[se], text, order[se], slot_lines=lines)
        out["voynich"][se] = r if r else {"n_labels": len(labels[se]), "skipped": True}
        print("voynich", se, len(labels[se]), r and (round(r["exact_same_page"]["obs"], 3),
              round(r["exact_same_page"]["null_mean"], 3), r["exact_same_page"]["p"]), flush=True)
    # simulated register: label-bearing pages that also carry running text
    sim = corp["sim"]
    stext = collections.defaultdict(list)
    for t in sim:
        stext[t["pg"]].append(t["w"])
    rng = random.Random(C.SEED + 1)
    all_entry_names = [n for v in page_names.values() for n in v]
    pos_all, neg_all, ord_all = [], [], []
    for se in LABEL_SECTIONS:
        pos, neg = [], []
        for pg, _ in labels[se]:
            if pg in page_names:
                pos.append((pg, rng.choice(page_names[pg])))
                neg.append((pg, rng.choice(all_entry_names)))
        sorder = [p for p in order[se] if p in page_names]
        slines = C.to_lines([t for t in sim if t["se"] == se])
        for key, labs in (("sim_pos", pos), ("sim_neg", neg)):
            r = C.t3(labs, stext, sorder, slot_lines=slines)
            out[key][se] = r if r else {"n_labels": len(labs), "skipped": True}
        pos_all += pos
        neg_all += neg
        ord_all += sorder
    for key, labs in (("sim_pos", pos_all), ("sim_neg", neg_all)):
        out[key]["all"] = C.t3(labs, stext, ord_all)
        r = out[key]["all"]["exact_same_page"]
        print(key, "all", len(labs), round(r["obs"], 3), round(r["null_mean"], 3), r["p"])
    secs = [s for s in LABEL_SECTIONS if not out["voynich"][s].get("skipped")]
    adj = C.holm([out["voynich"][s]["exact_same_page"]["p"] for s in secs])
    for s, a in zip(secs, adj):
        out["voynich"][s]["p_holm_sections"] = a
    out["_meta"] = {"seed": C.SEED, "n_perm": C.N_PERM}
    C.dump(out, "t3_labels.json")


if __name__ == "__main__":
    main()
