#!/usr/bin/env python3
"""Round 116 step 9: reconcile the ink segments with ZL, RF1b and v101 (after segmentation; prereg section 6) and
write the versioned outputs.

Per line, three independent monotone DP alignments of the segment sequence (with ink-gap tokens >= 0.2 p) to the
unit sequence of ZL, RF1b (round 108's per-line strings; @152 -> d, @222 -> y as in round 115) and v101
(data115/v101_eva_map.json): substitution 0 same type / 0.5 unit in the segment's top 3 / 1 otherwise;
insertion / deletion 1; word space vs ink gap 0, unmatched space or gap 0.5.
Outputs (nothing of round 115 is overwritten):
  data116/ink_glyphs/ink_glyphs.jsonl.gz   one record per line: segments with frame x, page polygon, type, top 3,
                                           conf, cut confidences, trace, aligned zl / rf / v101 unit (and ZL word)
  data116/ink_reading/pages/<page>.json    layer ink116 (round 115's page schema)
  data116/atlas/index.json, inst/<key>.json  atlas instances from the segments (round 115 schema, version 116.1)
  data116/missed_symbols.json              segments aligned to no unit of ZL, RF1b or v101, conf >= 0.5,
                                           width <= 1.2 p (not a drawing)
  results116/reconcile.json                counts
"""
import collections
import gzip
import json
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib116 as L  # noqa: E402
import lib10  # noqa: E402

RF_FOLD = {"@152": "d", "@222": "y"}
COMPOUND = {"qo": ["q", "o"], "tch": ["t", "ch"], "pch": ["p", "ch"], "dch": ["d", "ch"], "fch": ["f", "ch"],
            "sch": ["s", "ch"]}


def tok_line(s):
    out = []
    for w in [w for w in s.replace(",", ".").replace("-", ".").split(".") if w]:
        if out:
            out.append(" ")
        for u in lib10.tokenize(w.replace("!", ""), "10b"):
            for v in COMPOUND.get(u, [u]):
                out.append(RF_FOLD.get(v, v))
    return out


def align(seq_ink, seq_tr):
    """seq_ink: [(' ',) gap | (type, top3)], seq_tr: units with ' '; returns pairs (i or None, j or None)."""
    n, m = len(seq_ink), len(seq_tr)
    D = np.zeros((n + 1, m + 1))
    B = np.zeros((n + 1, m + 1), np.int8)

    def dcost(x):
        return 0.5 if x[0] == " " else 1.0

    def icost(u):
        return 0.5 if u == " " else 1.0
    for i in range(1, n + 1):
        D[i, 0] = D[i - 1, 0] + dcost(seq_ink[i - 1]); B[i, 0] = 1
    for j in range(1, m + 1):
        D[0, j] = D[0, j - 1] + icost(seq_tr[j - 1]); B[0, j] = 2
    for i in range(1, n + 1):
        a = seq_ink[i - 1]
        for j in range(1, m + 1):
            u = seq_tr[j - 1]
            if (a[0] == " ") != (u == " "):
                sub = 99.0
            elif u == " ":
                sub = 0.0
            else:
                sub = 0.0 if a[0] == u else (0.5 if u in a[1] else 1.0)
            c1, c2, c3 = D[i - 1, j] + dcost(a), D[i, j - 1] + icost(u), D[i - 1, j - 1] + sub
            if c3 <= c1 and c3 <= c2:
                D[i, j], B[i, j] = c3, 3
            elif c1 <= c2:
                D[i, j], B[i, j] = c1, 1
            else:
                D[i, j], B[i, j] = c2, 2
    i, j, out = n, m, []
    while i > 0 or j > 0:
        b = B[i, j]
        if b == 3:
            out.append((i - 1, j - 1)); i -= 1; j -= 1
        elif b == 1:
            out.append((i - 1, None)); i -= 1
        else:
            out.append((None, j - 1)); j -= 1
    return out[::-1]


def main():
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    reading = json.loads(L.READING108.read_text())
    tr = {}
    for page, lns in reading["pages"].items():
        for ln in lns:
            if ln["kind"] == "zl_line":
                tr[f"{page}:{ln['n']}"] = ln
    v101 = json.loads((L.BASE / "data115" / "v101_eva_map.json").read_text())["lines_eva"]
    meta = L.page_meta()
    a115 = json.loads((L.BASE / "data115" / "atlas" / "index.json").read_text())
    pages_order = a115["pages"]
    pidx = {p: i for i, p in enumerate(pages_order)}
    recs, missed = [], []
    inst = collections.defaultdict(list)
    st = collections.Counter()
    outp = L.DATA / "ink_reading" / "pages"
    outp.mkdir(parents=True, exist_ok=True)
    for f in sorted((L.VAR / "seg").glob("*.json.gz")):
        page = f.name.split(".")[0]
        with Image.open(L.image_path(page)) as im:
            Wp, Hp = im.size
        hand = meta.get(page, {}).get("hand", "None")
        layer_lines = []
        for ln in json.load(gzip.open(f, "rt")):
            lid = ln["line"]
            segs = ln["segs"]
            if not segs:
                continue
            p = ln["p"]
            seq, sidx = [], []
            for k, s in enumerate(segs):
                if k and s["x0"] - segs[k - 1]["x1"] >= 0.2 * p:
                    seq.append((" ", ())); sidx.append(None)
                seq.append((s["type"], tuple(s["top3"]))); sidx.append(k)
            t = tr.get(lid) or {}
            zl = tok_line(t["zl"]) if t.get("zl") else []
            rf = tok_line(t["rf1b"]) if t.get("rf1b") else []
            vk = lid.replace(":", ".")
            vv = []
            for wd in v101.get(vk, []):
                if vv:
                    vv.append(" ")
                vv.extend(wd)
            al = {}
            for name, units in (("zl", zl), ("rf", rf), ("v101", vv)):
                got = {}
                wi = 0
                words = {}
                for j, u in enumerate(units):
                    if u == " ":
                        wi += 1
                    words[j] = wi
                for i, j in align(seq, units) if units else []:
                    if i is not None and sidx[i] is not None:
                        got[sidx[i]] = (units[j], words[j]) if j is not None and units[j] != " " else ("-", None)
                al[name] = (got, bool(units))
            zl_wlist = ("".join(zl).split(" ") if zl else [])
            out_segs, glyphs = [], []
            for k, s in enumerate(segs):
                z = al["zl"][0].get(k, ("-", None))
                r = al["rf"][0].get(k, ("-", None))
                v = al["v101"][0].get(k, ("-", None))
                rec = dict(k=k, x0=s["x0"], x1=s["x1"], t=s["type"], top3=s["top3"], conf=s["conf"], ptype=s["ptype"],
                           cut=s["cut"], poly=s["poly"], zl=z[0], rf=r[0], v101=v[0],
                           zl_word=zl_wlist[z[1]] if z[1] is not None and z[1] < len(zl_wlist) else None)
                out_segs.append(rec)
                st["segments"] += 1
                st["aligned_zl"] += z[0] != "-"
                st["same_as_zl"] += z[0] == s["type"]
                if s["poly"]:
                    P = np.array(s["poly"])
                    bx = [float(P[:, 0].min()), float(P[:, 1].min()), float(P[:, 0].max()), float(P[:, 1].max())]
                else:
                    bx = None
                flags = []
                if s["conf"] < 0.5:
                    flags.append("low")
                unal = z[0] == "-" and (r[0] == "-" or not al["rf"][1]) and (v[0] == "-" or not al["v101"][1])
                if (unal and al["zl"][1] and s["conf"] >= 0.5 and (s["x1"] - s["x0"]) <= 1.2 * p and bx):
                    flags.append("missed")
                    missed.append(dict(id=f"{lid}#{k}", page=page, line=lid, t=s["type"], conf=s["conf"],
                                       box=[round(bx[0] / Wp, 5), round(bx[1] / Hp, 5), round(bx[2] / Wp, 5),
                                            round(bx[3] / Hp, 5)], trace=ln.get("trace"),
                                       seen_in_training=bool(t.get("seen_in_training"))))
                if bx:
                    if glyphs and k and s["x0"] - segs[k - 1]["x1"] >= 0.2 * p:
                        glyphs.append(dict(t=" "))
                    glyphs.append(dict(t=s["type"], conf=s["conf"], box=dict(x=round(bx[0] / Wp, 5), y=round(bx[1] / Hp, 5),
                                                                          w=round((bx[2] - bx[0]) / Wp, 5),
                                                                          h=round((bx[3] - bx[1]) / Hp, 5)),
                                       zl=z[0], f=flags))
                    key = s["type"]
                    key = "at" + key[1:] if key.startswith("@") else ("plume" if key == "'" else key)
                    inst[key].append([f"{lid}#{k}", pidx.get(page, -1), int(bx[0] / Wp * 1e5), int(bx[1] / Hp * 1e5),
                                      int(bx[2] / Wp * 1e5), int(bx[3] / Hp * 1e5), hand, None,
                                      int(s["conf"] >= 0.7), None, s["conf"],
                                      z[1], None, None, rec["zl_word"]])
            recs.append(dict(line=lid, page=page, p=p, trace=ln.get("trace"), segs=out_segs))
            if glyphs:
                real = [g for g in glyphs if g["t"] != " "]
                xs = [g["box"]["x"] for g in real] + [g["box"]["x"] + g["box"]["w"] for g in real]
                ys = [g["box"]["y"] for g in real] + [g["box"]["y"] + g["box"]["h"] for g in real]
                text = [g["t"] for g in glyphs]
                layer_lines.append(dict(n=lid.split(":")[1], text="".join(text),
                                        box=dict(x=min(xs), y=min(ys), w=max(xs) - min(xs), h=max(ys) - min(ys)),
                                        glyphs=glyphs))
        L.dump(outp / f"{page}.json", dict(label="Ink segmentation (round 116, machine, unconfirmed)", font=True,
                                           note="Glyphs segmented from the ink alone (stroke graph + font v3 "
                                                "templates), typed by template; ZL is aligned afterwards only. "
                                                "Not a transcription.", lines=layer_lines))
    L.write_jsonl_gz(L.DATA / "ink_glyphs" / "ink_glyphs.jsonl.gz", recs)
    # atlas
    cols = ["id", "p", "x0", "y0", "x1", "y1", "h", "hyg", "cl", "out", "conf", "wi", "wp", "wl", "word"]
    idx = dict(a115)
    idx["version"] = "116.1"
    idx["label"] = "Symbol Atlas instances from ink segmentation (round 116, machine, unconfirmed)"
    idx["warning"] = ("Instances are round 116 ink segments typed by font v3 templates (type accuracy by eye is in "
                      "scripts116/REPORT116_INK_SEGMENTATION.md). 'cl' = conf >= 0.7, not a cleanliness verdict.")
    idx["n_glyphs"] = sum(len(v) for v in inst.values())
    types = []
    for t in a115["types"]:
        t = dict(t)
        t["n_inst"] = len(inst.get(t["key"], []))
        t["n_clean"] = sum(r[8] for r in inst.get(t["key"], []))
        types.append(t)
    idx["types"] = types
    L.dump(L.DATA / "atlas" / "index.json", idx)
    for key, rows in inst.items():
        rows.sort(key=lambda r: -r[10])
        L.dump(L.DATA / "atlas" / "inst" / f"{key}.json", dict(key=key, cols=cols, rows=rows))
    missed.sort(key=lambda m: -m["conf"])
    L.dump(L.DATA / "missed_symbols.json", dict(note="ink segments aligned to no unit of ZL, RF1b or v101 (conf >= 0.5, "
                                                     "width <= 1.2 p); candidates, not corrections",
                                                n=len(missed), spots=missed), indent=None)
    st["missed"] = len(missed)
    st["lines"] = len(recs)
    st["atlas_types_with_instances"] = len(inst)
    L.dump(L.RES / "reconcile.json", dict(st), indent=1)
    L.log("1169_reconcile", json.dumps(dict(st)))


if __name__ == "__main__":
    main()
