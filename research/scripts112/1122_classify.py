#!/usr/bin/env python3
"""Round 112 step 2: labels, confidences, clean flag, summaries, carving spots (prereg section 2, 6).

Reads DATA_ROOT/var/round112/metrics/*.json; writes
  data112/glyph_instances.jsonl.gz, data112/clean_pool.json, data112/pages/<page>.json (workshop body),
  results112/summary.json, results112/carving_spots.{json,tsv}.
python3 scripts112/1122_classify.py [--params results112/params.json] [--out-suffix ""]
The thresholds live in PARAMS (the prereg values) and may be overridden by a params file (the tuning
clause: dev pages only, before the sample is drawn; every change is logged in the report).
"""
import argparse
import collections
import hashlib
import json
import math
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib112 as L  # noqa: E402

PARAMS = {
    "INTRUSION": dict(tau=0.35, s=0.10, min_share=0.15),
    "MERGED": dict(tau=0.25, s=0.10, min_side=0.15),
    "FRAGMENT": dict(tau=0.55, s=0.10, floor=0.15, tall_above=0.0),
    "DRAWING": dict(tau=0.50, s=0.15, paint_share=0.15),
    "SPLIT": dict(tau=0.25, s=0.08, min_cluster=0.3, width_ratio=0.6),
    "DAMAGED": dict(tau=0.45, s=0.08),
    "AMBIGUOUS": dict(post=0.2, s=0.05, line_cer=0.5, weak_margin=0.05),
    "MIN_MED_N": 20,
}


def sig(m, tau, s):
    return 1.0 / (1.0 + math.exp(-(m - tau) / s))


def medians(insts, key, P):
    """med(u, hand) with the prereg fallbacks: (u, h) >= N, else u over hands, else height class."""
    by_uh, by_u, by_t = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
    for r in insts:
        v = r[key]
        if v is None or v <= 0:
            continue
        by_uh[(r["eva"], r["hand"])].append(v)
        by_u[r["eva"]].append(v)
        by_t[r["eva"] in L.TALL].append(v)
    N = P["MIN_MED_N"]
    out = {}

    def get(u, h):
        if len(by_uh.get((u, h), [])) >= N:
            return float(np.median(by_uh[(u, h)]))
        if len(by_u.get(u, [])) >= N:
            return float(np.median(by_u[u]))
        return float(np.median(by_t[u in L.TALL])) if by_t[u in L.TALL] else 1.0
    for key_ in {(r["eva"], r["hand"]) for r in insts}:
        out[key_] = get(*key_)
    return out


def classify(r, med_len, med_w, line, page, P):
    p_ = P
    lab = {}
    ml = med_len[(r["eva"], r["hand"])]
    own = r["own_len"]
    # AMBIGUOUS
    amb = []
    if r["post"] < p_["AMBIGUOUS"]["post"]:
        amb.append(sig(p_["AMBIGUOUS"]["post"] - r["post"], 0.0, p_["AMBIGUOUS"]["s"]) if r["post"] < p_["AMBIGUOUS"]["post"] else 0)
    if own < p_["FRAGMENT"]["floor"] * ml:
        amb.append(sig(1 - own / ml, 1 - p_["FRAGMENT"]["floor"], 0.05))
    if line["cer"] is not None and line["cer"] > p_["AMBIGUOUS"]["line_cer"]:
        amb.append(sig(line["cer"], p_["AMBIGUOUS"]["line_cer"], 0.1))
    if line["status"] == "weak" and (line.get("margin") is None or line["margin"] < p_["AMBIGUOUS"]["weak_margin"]):
        amb.append(0.75)
    if amb:
        lab["AMBIGUOUS"] = max(0.5, max(amb))
    # INTRUSION
    share = r["foreign"] / r["total"] if r["total"] > 0 else 0.0
    if r["foreign"] >= p_["INTRUSION"]["tau"] and share >= p_["INTRUSION"]["min_share"]:
        lab["INTRUSION"] = sig(r["foreign"], p_["INTRUSION"]["tau"], p_["INTRUSION"]["s"])
    # MERGED
    # prereg form: m = the larger side, both sides >= min_side (0.15 p). Tuned form (min_side < 0.15): the
    # smaller side is the metric (any shared component with >= min_side on both sides), tau = min_side.
    if p_["MERGED"]["min_side"] >= 0.15:
        m_mer, t_mer = r["merged"], p_["MERGED"]["tau"]
    else:
        m_mer, t_mer = r.get("merged_min", 0.0), p_["MERGED"]["min_side"]
    if m_mer >= t_mer and m_mer > 0:
        lab["MERGED"] = sig(m_mer, t_mer, p_["MERGED"]["s"] / 2)
    # FRAGMENT
    ratio = own / ml if ml > 0 else 1.0
    m_frag = 1 - ratio
    if p_["FRAGMENT"]["floor"] <= ratio < 1 - p_["FRAGMENT"]["tau"]:
        lab["FRAGMENT"] = sig(m_frag, p_["FRAGMENT"]["tau"], p_["FRAGMENT"]["s"])
    if r["eva"] in L.TALL and own >= p_["FRAGMENT"]["floor"] * ml and r["above"] <= p_["FRAGMENT"]["tall_above"]:
        lab["FRAGMENT"] = max(lab.get("FRAGMENT", 0), sig(1.0, p_["FRAGMENT"]["tau"], p_["FRAGMENT"]["s"]))
    # DRAWING
    paint = r["paint"] or 0.0
    m_draw = max(r["drawing_len"] + r["unowned"], paint / p_["DRAWING"]["paint_share"] * 0.5)
    if m_draw >= p_["DRAWING"]["tau"]:
        lab["DRAWING"] = sig(m_draw, p_["DRAWING"]["tau"], p_["DRAWING"]["s"])
    # SPLIT (a); (b) is set across pairs in main()
    cl = [c for c in r["clusters"] if c >= p_["SPLIT"]["min_cluster"] * ml]
    if len(cl) >= 2 and r["gap_max"] >= p_["SPLIT"]["tau"]:
        lab["SPLIT"] = sig(r["gap_max"], p_["SPLIT"]["tau"], p_["SPLIT"]["s"])
        r["split_kind"] = "a: ink shows two"
    # DAMAGED
    if r["dark"] is not None and page["dark_med"]:
        m_dam = 1 - r["dark"] / page["dark_med"]
        r["m_damaged"] = round(m_dam, 4)
        if m_dam >= p_["DAMAGED"]["tau"]:
            lab["DAMAGED"] = sig(m_dam, p_["DAMAGED"]["tau"], p_["DAMAGED"]["s"])
    r["m_fragment"] = round(m_frag, 4)
    r["m_drawing"] = round(m_draw, 4)
    r["foreign_share"] = round(share, 4)
    r["med_len"] = round(ml, 4)
    return lab


def primary(lab):
    for c in L.CLASSES:
        if c in lab:
            return c
    return "CLEAN"


def load_pages():
    meta = L.page_meta()
    pages = []
    for f in sorted((L.VAR / "metrics").glob("*.json")):
        d = json.loads(f.read_text())
        if "instances" not in d:
            continue
        pm = meta.get(d["page"], {})
        for r in d["instances"]:
            r["page"] = d["page"]
            r["hand"] = pm.get("hand", "?")
            r["section"] = pm.get("section", "?")
            r["currier"] = pm.get("currier", "?")
            r["trace"] = d["trace"]
        pages.append(d)
    return pages


def run(P, suffix=""):
    pages = load_pages()
    insts = [r for d in pages for r in d["instances"]]
    med_len = medians(insts, "own_len", P)
    med_w = medians(insts, "width", P)
    lines = {ln["line"]: ln for d in pages for ln in d["lines"]}
    pinfo = {d["page"]: d for d in pages}
    by_line = collections.defaultdict(list)
    for r in insts:
        r["labels"] = classify(r, med_len, med_w, lines[r["line"]], pinfo[r["page"]], P)
        by_line[r["line"]].append(r)
    # SPLIT (b): adjacent units of one word, one component, narrower than 0.6 x their median widths
    carving = []
    for ln, rs in by_line.items():
        rs.sort(key=lambda r: r["k"])
        line = lines[ln]
        kinds = line.get("zl_kinds") or []
        # word gaps of the line
        gaps = []
        for a_, b_ in zip(rs, rs[1:]):
            if a_["own_x"] and b_["own_x"]:
                gaps.append((a_, b_, (b_["own_x"][0] - a_["own_x"][1]) / line["p"]))
        wg = [g for a_, b_, g in gaps if a_["w"] != b_["w"]]
        med_wg = float(np.median(wg)) if wg else 0.5
        for a_, b_, g in gaps:
            shared = set(a_["comps"]) & set(b_["comps"])
            if a_["w"] == b_["w"]:
                wsum = med_w[(a_["eva"], a_["hand"])] + med_w[(b_["eva"], b_["hand"])]
                span = (max(a_["own_x"][1], b_["own_x"][1]) - min(a_["own_x"][0], b_["own_x"][0])) / line["p"]
                ratio = span / wsum if wsum > 0 else 1.0
                if len(set(a_["comps"]) | set(b_["comps"])) == 1 and shared and ratio <= P["SPLIT"]["width_ratio"]:
                    m = 0.25 + (P["SPLIT"]["width_ratio"] - ratio)
                    c = sig(m, P["SPLIT"]["tau"], P["SPLIT"]["s"])
                    for r in (a_, b_):
                        r["labels"]["SPLIT"] = max(r["labels"].get("SPLIT", 0), c)
                        r["split_kind"] = "b: two units, ink shows one"
                    carving.append(dict(kind="two units, ink shows one glyph", page=a_["page"], line=ln, k=[a_["k"], b_["k"]],
                                        eva=[a_["eva"], b_["eva"]], word=a_["word"], width_ratio=round(ratio, 3), conf=round(c, 3)))
                if g >= 0.5 and g >= 0.8 * med_wg:
                    carving.append(dict(kind="ink gap, no ZL space", page=a_["page"], line=ln, k=[a_["k"], b_["k"]],
                                        eva=[a_["eva"], b_["eva"]], word=a_["word"], gap_p=round(g, 3), line_word_gap_p=round(med_wg, 3)))
            else:
                kind = kinds[a_["w"]] if a_["w"] < len(kinds) else "dot"
                if kind == "dot" and g < 0.05 and shared:
                    carving.append(dict(kind="ZL space, ink joined", page=a_["page"], line=ln, k=[a_["k"], b_["k"]],
                                        eva=[a_["eva"], b_["eva"]], words=[a_["word"], b_["word"]], gap_p=round(g, 3)))
    for r in insts:
        if "SPLIT" in r["labels"] and r.get("split_kind", "").startswith("a"):
            carving.append(dict(kind="one unit, ink shows two", page=r["page"], line=r["line"], k=[r["k"]], eva=[r["eva"]],
                                word=r["word"], gap_p=r["gap_max"], conf=round(r["labels"]["SPLIT"], 3)))
    for r in insts:
        lab = r["labels"]
        r["primary"] = primary(lab)
        r["clean"] = not lab
        conf_clean = 1.0
        for c in lab.values():
            conf_clean *= (1 - c)
        r["conf"] = round(lab[r["primary"]] if lab else 1.0, 4)
        r["clean_conf"] = round(conf_clean, 4)
        r["labels"] = {k: round(v, 4) for k, v in lab.items()}
    return pages, insts, carving, med_len


def to_record(r, pg):
    W, H = pg["width"], pg["height"]
    x0, y0, x1, y1 = r["box_page"]
    out = dict(id=r["id"], page=r["page"], line=r["line"].replace(".", ":", 1), k=r["k"], eva=r["eva"], word=r["word"],
               word_index=r["w"], word_pos=r["pos"], hand=r["hand"], section=r["section"], currier=r["currier"],
               trace=r["trace"], box_frame=r["cell"], box_page=r["box_page"],
               box_frac=[round(max(0, x0 / W), 5), round(max(0, y0 / H), 5), round(min(1, x1 / W), 5), round(min(1, y1 / H), 5)],
               hull_page=r["hull"], strokes=r["strokes"][:40], post=r["post"], primary=r["primary"], labels=r["labels"],
               conf=r["conf"], clean=r["clean"], clean_conf=r["clean_conf"],
               metrics=dict(own_len=r["own_len"], med_len=r["med_len"], width=r["width"], foreign=r["foreign"],
                            foreign_share=r["foreign_share"], foreign_by=r["foreign_by"], merged=r["merged"], merged_min=r.get("merged_min"),
                            merged_with=r["merged_with"], above=r["above"], drawing=r["m_drawing"], paint=r["paint"],
                            gap_max=r["gap_max"], clusters=r["clusters"], damaged=r.get("m_damaged"), split_kind=r.get("split_kind")))
    return out


def workshop_body(recs, pg, version):
    W, H = pg["width"], pg["height"]
    ins = []
    for r in recs:
        b = r["box_frac"]
        if b[2] <= b[0] or b[3] <= b[1]:
            continue
        d = dict(id=r["id"], glyph=r["eva"], hand=r["hand"], hygiene=r["primary"].lower(), box=b,
                 line=r["line"], word=r["word"][:120], conf=r["conf"])
        c = L.SHAPE_CLS.get(r["eva"])
        if c:
            d["cls"] = c
        if r["labels"]:
            d["labels"] = {k.lower(): v for k, v in r["labels"].items()}
        if r["strokes"]:
            d["strokes"] = r["strokes"][:40]
        if r["hull_page"]:
            d["poly"] = [[round(min(1, max(0, x / W)), 5), round(min(1, max(0, y / H)), 5)] for x, y in r["hull_page"][:24]]
        ins.append(d)
    return dict(source="round-112", version=version, instances=ins)


def rate_table(recs, key):
    t = collections.defaultdict(collections.Counter)
    for r in recs:
        t[key(r)][r["primary"]] += 1
        t[key(r)]["_n"] += 1
        t[key(r)]["_clean"] += r["clean"]
        t[key(r)]["_intrusion_any"] += "INTRUSION" in r["labels"]
    out = {}
    for k, c in sorted(t.items(), key=lambda kv: str(kv[0])):
        n = c["_n"]
        out[str(k)] = dict(n=n, clean=round(c["_clean"] / n, 4), intrusion_any=round(c["_intrusion_any"] / n, 4),
                           primary={x: round(c[x] / n, 4) for x in L.ALL_CLASSES})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--params", default="")
    ap.add_argument("--version", default="v1")
    ap.add_argument("--no-write-data", action="store_true")
    a = ap.parse_args()
    P = json.loads(json.dumps(PARAMS))
    if a.params:
        for k, v in json.loads(open(a.params).read()).items():
            if isinstance(v, dict):
                P[k].update(v)
            else:
                P[k] = v
    pages, insts, carving, med_len = run(P)
    pinfo = {d["page"]: d for d in pages}
    recs = [to_record(r, pinfo[r["page"]]) for r in insts]
    code_hash = hashlib.sha256(b"".join(open(f, "rb").read() for f in sorted(
        str(p) for p in (L.BASE / "scripts112").glob("112[0-2]_*.py")))).hexdigest()[:16]
    n = len(recs)
    # line position
    first_w = collections.defaultdict(lambda: 10 ** 9); last_w = collections.defaultdict(int)
    for r in recs:
        first_w[r["line"]] = min(first_w[r["line"]], r["word_index"]); last_w[r["line"]] = max(last_w[r["line"]], r["word_index"])

    def wpos(r):
        return "first word" if r["word_index"] == first_w[r["line"]] else ("last word" if r["word_index"] == last_w[r["line"]] else "middle")
    intr_above = collections.Counter()
    for r in recs:
        if "INTRUSION" in r["labels"] and r["metrics"]["foreign_by"]:
            src = max(r["metrics"]["foreign_by"], key=r["metrics"]["foreign_by"].get)
            ln = int(r["line"].split(":")[1]) if r["line"].split(":")[1].isdigit() else None
            if ln is not None and src.isdigit():
                intr_above["above" if int(src) < ln else "below"] += 1
    summ = dict(
        version=a.version, code_hash=code_hash, params=P, n_instances=n, n_pages=len(pages),
        n_lines=len({r["line"] for r in recs}),
        trace=dict(collections.Counter(r["trace"] for r in recs)),
        clean_share=round(sum(r["clean"] for r in recs) / n, 4),
        primary=dict(collections.Counter(r["primary"] for r in recs).most_common()),
        any_label={c: sum(c in r["labels"] for r in recs) for c in L.CLASSES},
        intrusion_direction=dict(intr_above),
        by_hand=rate_table(recs, lambda r: r["hand"]), by_section=rate_table(recs, lambda r: r["section"]),
        by_currier=rate_table(recs, lambda r: r["currier"]), by_trace=rate_table(recs, lambda r: r["trace"]),
        by_word_position=rate_table(recs, wpos), by_unit=rate_table(recs, lambda r: r["eva"]),
        split_by_unit=dict(collections.Counter(r["eva"] for r in recs if "SPLIT" in r["labels"]).most_common(25)),
        split_by_hand=dict(collections.Counter(r["hand"] for r in recs if "SPLIT" in r["labels"]).most_common()),
        carving=dict(collections.Counter(c["kind"] for c in carving)),
        carving_pairs=dict(collections.Counter("+".join(c["eva"]) for c in carving).most_common(25)),
    )
    sfx = "" if a.version == "v1" else "_" + a.version
    L.dump(L.RES / f"summary{sfx}.json", summ)
    if a.no_write_data:
        print(json.dumps({k: summ[k] for k in ("n_instances", "clean_share", "primary", "any_label", "carving")}, indent=1))
        return
    L.write_jsonl_gz(L.DATA / f"glyph_instances{sfx}.jsonl.gz", recs)
    pool = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in sorted(recs, key=lambda r: -r["clean_conf"]):
        if r["clean"]:
            pool[r["eva"]][r["hand"]].append(dict(id=r["id"], page=r["page"], line=r["line"], box_frame=r["box_frame"],
                                                  box_page=r["box_page"], conf=r["clean_conf"]))
    L.dump(L.DATA / f"clean_pool{sfx}.json", dict(note="clean instances per EVA unit and hand, best first (round 112)",
                                                  version=a.version, pool=pool), indent=None)
    L.dump(L.RES / f"carving_spots{sfx}.json", dict(note="ink vs transcription carving candidates, not corrections",
                                                   n=len(carving), spots=carving), indent=None)
    with open(L.RES / f"carving_spots{sfx}.tsv", "w") as fh:
        fh.write("kind\tpage\tline\tk\teva\tword(s)\tmeasure\n")
        for c in carving:
            meas = c.get("gap_p", c.get("width_ratio"))
            fh.write(f"{c['kind']}\t{c['page']}\t{c['line']}\t{','.join(map(str, c['k']))}\t{'+'.join(c['eva'])}\t"
                     f"{c.get('word') or ' '.join(c.get('words', []))}\t{meas}\n")
    by_page = collections.defaultdict(list)
    for r in recs:
        by_page[r["page"]].append(r)
    for pg, rs in by_page.items():
        L.dump(L.DATA / "pages" / f"{pg}.json", workshop_body(rs, pinfo[pg], f"round-112 {a.version} {code_hash}"), indent=None)
    print(json.dumps({k: summ[k] for k in ("n_instances", "clean_share", "primary", "carving")}, indent=1))


if __name__ == "__main__":
    main()
