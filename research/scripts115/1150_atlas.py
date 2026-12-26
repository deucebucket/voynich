#!/usr/bin/env python3
"""Round 115 step 2: the Symbol Atlas data (types, instance lists, usage tables, compact corpus).

Inputs: corpus 10b (voynich_all), round-112 glyph instances, font v3 mapping, ZL3b @-codes, round-115 crops
(1151_crops.py) for the shape-outlier score.  Output: data115/atlas/{index,corpus}.json, inst/<key>.json,
usage/<key>.json; results115/atlas_coverage.json (acceptance A1/A2 asserted).

Usage definitions (shared with the dashboard's browser code; see data115/README.md):
  glyph alphabet  corpus-10b units with the compound tokenizer units split (qo -> q o, tch -> t ch, ...)
  word_pos        alone (1-glyph word) / start / end / middle
  line_pos        word index in its line: first, 2nd, 3rd, 3rd-last, 2nd-last, last, else middle
                  (precedence first > last > 2nd > 2nd-last > 3rd > 3rd-last)
  line_initial    first glyph of the line's first word; line_final: last glyph of its last word
  para            paragraph lines only (lt == 'paragraph'): first line / body / last line of the paragraph
                  (a one-line paragraph counts as first line)
  left / right    neighbour glyph inside the word, '#' at a word edge
Counts only; no meanings.
"""
import collections
import json
import re
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib115 as L  # noqa: E402
import lib10  # noqa: E402

OUT = L.DATA / "atlas"
LINE_POS = ["first", "2nd", "3rd", "middle", "3rd-last", "2nd-last", "last"]
PARA = ["first line", "body", "last line"]
HYG = ["CLEAN", "MERGED", "AMBIGUOUS", "INTRUSION", "FRAGMENT", "SPLIT", "DRAWING", "DAMAGED"]
WARNING = ("Clean / mess tabs use round 112's automatic hygiene labels. Its CLEAN flag failed its preregistered "
           "target: only 46% of flagged-clean instances are a clean single glyph by eye (target 85%). "
           "Treat 'Flagged clean' as 'less messy', not as verified.")


def line_pos_bin(i, n):
    if i == 0:
        return 0
    if i == n - 1:
        return 6
    if i == 1:
        return 1
    if i == n - 2:
        return 5
    if i == 2:
        return 2
    if i == n - 3:
        return 4
    return 3


def word_pos(j, n):
    return "alone" if n == 1 else "start" if j == 0 else "end" if j == n - 1 else "middle"


def book_order():
    order = {}
    for f in L.IMAGES.glob("*.jpg"):
        m = re.match(r"(\d+)-(.+)\.jpg$", f.name)
        if m:
            order[m.group(2)] = int(m.group(1))
    return order


def zl_codes():
    t = (L.SRC / "ZL3b-n.txt").read_text(encoding="latin-1")
    body = collections.Counter()
    comment = collections.Counter()
    for line in t.splitlines():
        if line.startswith("#"):
            for c in re.findall(r"@(\d+);", line):
                comment["@" + c] += 1      # e.g. '# Symbol in lower right corner: @255;'
            continue
        if not line.startswith("<f"):
            continue
        txt = line.split(">", 1)[1] if ">" in line else ""
        com = " ".join(re.findall(r"<![^>]*>", txt))
        # alternatives [a:b]: ZL convention keeps the first reading; codes only in a later reading count as comment
        for alt in re.findall(r"\[([^\]]*)\]", txt):
            for c in re.findall(r"@(\d+);", ":".join(alt.split(":")[1:])):
                comment["@" + c] += 1
        txt = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", txt)
        for c in re.findall(r"@(\d+);", re.sub(r"<![^>]*>", "", txt)):
            body["@" + c] += 1
        for c in re.findall(r"@(\d+);", com):
            comment["@" + c] += 1
    return body, comment


def main():
    order = book_order()
    toks = lib10.load_corpus("voynich_all", version="10b")
    raw_units = collections.Counter(u for t in toks for u in t["u"])
    # ---------------- lines of the corpus in the glyph alphabet
    lines = []          # dict(pg, ln, par, lt, hd, cu, se, words=[[glyphs]], wid=[...], wtxt=[...])
    for t in toks:
        if not lines or lines[-1]["ln"] != t["ln"]:
            lines.append(dict(pg=t["pg"], ln=t["ln"], par=t.get("par"), lt=t.get("lt"), hd=str(t.get("hd") or "?"),
                              cu=str(t.get("cu") or "?"), se=str(t.get("se") or "?"), words=[], wtxt=[]))
        lines[-1]["words"].append(L.atomic(t["u"]))
        lines[-1]["wtxt"].append(t["w"])
    # paragraph position
    par_lines = collections.defaultdict(list)
    for i, ln in enumerate(lines):
        if ln["lt"] == "paragraph" and ln["par"]:
            par_lines[ln["par"]].append(i)
    for idx in par_lines.values():
        for q, i in enumerate(idx):
            lines[i]["pp"] = 0 if q == 0 else 2 if q == len(idx) - 1 else 1
    pages = sorted({ln["pg"] for ln in lines} | set(), key=lambda p: (order.get(p, 9999), p))
    pidx = {p: i for i, p in enumerate(pages)}
    alphabet = sorted({g for ln in lines for w in ln["words"] for g in w}, key=lambda g: (g.startswith("@"), g))
    hands = sorted({ln["hd"] for ln in lines})
    sections = sorted({ln["se"] for ln in lines})

    # ---------------- per-glyph usage tables
    U = collections.defaultdict(lambda: dict(
        n=0, word_pos=collections.Counter(), line_pos=[0] * 7, line_initial=0, line_final=0, para=[0] * 3,
        heat=[0] * len(pages), by_hand=collections.Counter(), by_section=collections.Counter(),
        by_currier=collections.Counter(), left=collections.Counter(), right=collections.Counter(),
        words=collections.Counter()))
    base = dict(line_pos=[0] * 7, para=[0] * 3, word_pos=collections.Counter(), by_hand=collections.Counter(),
                by_section=collections.Counter(), by_currier=collections.Counter(), heat=[0] * len(pages), n=0)
    n_lines = 0
    for ln in lines:
        ws = ln["words"]
        if not ws:
            continue
        n_lines += 1
        U[ws[0][0]]["line_initial"] += 1
        U[ws[-1][-1]]["line_final"] += 1
        for wi, w in enumerate(ws):
            lp = line_pos_bin(wi, len(ws))
            for j, g in enumerate(w):
                u = U[g]
                u["n"] += 1
                wp = word_pos(j, len(w))
                u["word_pos"][wp] += 1
                u["line_pos"][lp] += 1
                if "pp" in ln:
                    u["para"][ln["pp"]] += 1
                    base["para"][ln["pp"]] += 1
                u["heat"][pidx[ln["pg"]]] += 1
                u["by_hand"][ln["hd"]] += 1
                u["by_section"][ln["se"]] += 1
                u["by_currier"][ln["cu"]] += 1
                u["left"][w[j - 1] if j > 0 else "#"] += 1
                u["right"][w[j + 1] if j < len(w) - 1 else "#"] += 1
                u["words"][ln["wtxt"][wi]] += 1
                base["n"] += 1
                base["word_pos"][wp] += 1
                base["line_pos"][lp] += 1
                base["heat"][pidx[ln["pg"]]] += 1
                base["by_hand"][ln["hd"]] += 1
                base["by_section"][ln["se"]] += 1
                base["by_currier"][ln["cu"]] += 1

    # ---------------- round-112 instances
    insts = list(L.read_jsonl_gz(L.INST112))
    by_line_word = collections.defaultdict(list)
    for r in insts:
        by_line_word[(r["line"].replace(":", ":"), r["word_index"])].append(r)

    def frac5(b):
        return [int(round(v * 1e5)) for v in b]

    def word_box(line, wi):
        rs = by_line_word.get((line, wi))
        if not rs:
            return None
        bs = [r["box_frac"] for r in rs]
        return [pidx.get(rs[0]["page"], -1)] + frac5([min(b[0] for b in bs), min(b[1] for b in bs),
                                                      max(b[2] for b in bs), max(b[3] for b in bs)])

    # word occurrences -> boxes (corpus line ids 'f1r:1' == round-112 line ids)
    word_occ = collections.defaultdict(list)
    for ln in lines:
        for wi, wt in enumerate(ln["wtxt"]):
            if len(word_occ[wt]) < 3:
                b = word_box(ln["ln"], wi)
                if b and b[0] >= 0:
                    word_occ[wt].append(b)

    # crops for the outlier score
    crops = {}
    for f in sorted((L.VAR / "crops").glob("*.npz")):
        if f.name.endswith(".tmp.npz"):
            continue
        z = np.load(f)
        for i, im in zip(z["ids"], z["img"]):
            crops[str(i)] = im
    L.log("1150_atlas", f"crops loaded: {len(crops)}")

    def tkey(eva):
        return "unk" if eva == "?" else L.key_of(eva)

    groups = collections.defaultdict(list)
    for r in insts:
        groups[r["eva"]].append(r)
    # compound instances: first component followed by the second in the same word
    by_id = {r["id"]: r for r in insts}
    comp_rows = collections.defaultdict(list)
    for r in insts:
        for cu, (a, b) in L.COMPOUND.items():
            if r["eva"] == a:
                nxt = by_id.get(f"{r['page']}.{r['line'].split(':')[1]}.{r['k'] + 1}")
                if nxt and nxt["eva"] == b and nxt["word_index"] == r["word_index"]:
                    comp_rows[cu].append((r, nxt))

    def outlier_scores(rs):
        ims = [crops.get(r["id"]) for r in rs]
        ok = [i for i, im in enumerate(ims) if im is not None]
        if len(ok) < 5:
            return [None] * len(rs), False
        A = np.stack([ims[i].astype(np.float32).ravel() / 255 for i in ok])
        clean = [q for q, i in enumerate(ok) if rs[i]["clean"]]
        ref = clean if len(clean) >= 5 else list(range(len(ok)))
        M = np.median(A[ref], 0)
        d = np.sqrt(((A - M) ** 2).sum(1))
        med = np.median(d[ref])
        mad = 1.4826 * np.median(np.abs(d[ref] - med)) or 1e-6
        z = (d - med) / mad
        out = [None] * len(rs)
        for q, i in enumerate(ok):
            out[i] = round(float(z[q]), 2)
        return out, True

    hand_of = lambda r: "?" if str(r.get("hand") or "None") == "None" else str(r["hand"])  # noqa: E731
    wl_of = {}
    for (line, wi), rs in by_line_word.items():
        wl_of[(line, wi)] = len(rs)

    def row(r, out, box=None):
        b = box or r["box_frac"]
        return [r["id"], pidx.get(r["page"], -1)] + frac5(b) + [
            hand_of(r), HYG.index(r["primary"]), 1 if r["clean"] else 0, out, round(r.get("post") or 0, 3),
            r["word_index"], r["word_pos"], wl_of.get((r["line"], r["word_index"]), 0), r["word"]]

    font = {g["glyph"]: g for g in json.loads((L.FONT / "mapping.json").read_text())["glyphs"]}
    font_by_eva = {}
    for g in font.values():
        e = g.get("eva_input") or ""
        if e:
            font_by_eva[e.rstrip(";")] = g
    zl_body, zl_comment = zl_codes()

    # ---------------- type list
    atoms = set(alphabet) | {r["eva"] for r in insts} | set(zl_body) | set(zl_comment)
    atoms |= {"@" + g["glyph"][2:] for g in font.values() if g["kind"].startswith("odd")}
    atoms |= {e for e in font_by_eva if not e.startswith("@") and e not in L.COMPOUND}
    types = []
    inst_files = {}
    seen_ids = set()
    for t in sorted(atoms, key=lambda g: (g.startswith("@"), g == "?", g)):
        rs = groups.get(t, [])
        outs, ready = outlier_scores(rs)
        order_rows = sorted(zip(rs, outs), key=lambda x: (0 if x[0]["clean"] else 1, 9e9 if x[1] is None else x[1]))
        rows = [row(r, o) for r, o in order_rows]
        seen_ids.update(r["id"] for r in rs)
        key = tkey(t)
        fe = font_by_eva.get(t) or font_by_eva.get(t.rstrip("h")) if t.startswith("@") else font_by_eva.get(t)
        if t.startswith("@") and t.endswith("h"):
            fe = font_by_eva.get(t[:-1])
        u = U.get(t)
        n_corpus = u["n"] if u else 0
        flags = []
        cnt = max(n_corpus, len(rs), zl_body.get(t, 0))
        if 0 < cnt <= 3:
            flags.append("rare")
        if cnt == 1:
            flags.append("unique")
        placeholder = bool(fe and "placeholder" in (fe.get("source_v3") or ""))
        if placeholder:
            flags.append("placeholder")
        if not fe:
            flags.append("no-font-glyph")
        if t.startswith("@") and zl_comment.get(t) and not zl_body.get(t) and not n_corpus:
            flags.append("comment-only")
        if not rs:
            flags.append("no-instances")
        kind = ("illegible" if t == "?" else "mark" if t == "'" else "bench" if t in L.BENCHES else
                "odd-bench" if t.startswith("@") and t.endswith("h") else "odd" if t.startswith("@") else "base")
        th = collections.Counter(hand_of(r) for r in rs)
        if not rs and u:
            th = collections.Counter(u["by_hand"])
        ft = ("c" + t[:-1] + ";h") if kind == "odd-bench" else L.font_text(t) if t != "?" else "?"
        types.append(dict(key=key, t=t, kind=kind, font_text=ft, master=fe["glyph"] if fe else None,
                          placeholder=placeholder, n_corpus=n_corpus, n_zl_comment=zl_comment.get(t, 0),
                          n_inst=len(rs), n_clean=sum(1 for r in rs if r["clean"]), hands=dict(th), flags=flags,
                          outlier_ready=ready))
        inst_files[key] = dict(key=key, cols=["id", "p", "x0", "y0", "x1", "y1", "h", "hyg", "cl", "out", "conf", "wi",
                                              "wp", "wl", "word"], rows=rows)
    for cu, parts in L.COMPOUND.items():
        prs = comp_rows.get(cu, [])
        rows = []
        for a, b in sorted(prs, key=lambda x: (0 if x[0]["clean"] and x[1]["clean"] else 1)):
            bx = [min(a["box_frac"][0], b["box_frac"][0]), min(a["box_frac"][1], b["box_frac"][1]),
                  max(a["box_frac"][2], b["box_frac"][2]), max(a["box_frac"][3], b["box_frac"][3])]
            rr = row(a, None, bx)
            rr[8] = 1 if (a["clean"] and b["clean"]) else 0
            rows.append(rr)
        key = "cmp_" + cu
        types.append(dict(key=key, t=cu, kind="compound", font_text=cu, master=None, placeholder=False,
                          n_corpus=raw_units.get(cu, 0), n_zl_comment=0, n_inst=len(rows),
                          n_clean=sum(r[8] for r in rows), hands=dict(collections.Counter(r[6] for r in rows)),
                          flags=["compound"] + ([] if rows else ["no-instances"]), parts=parts, outlier_ready=False))
        inst_files[key] = dict(key=key, cols=inst_files["a"]["cols"], rows=rows)

    # ---------------- acceptance A1 / A2
    keys_t = {x["t"] for x in types}
    missing_10b = [u for u in raw_units if u not in keys_t]
    all_codes = set(zl_body) | set(zl_comment) | {u for u in raw_units if u.startswith("@")} | \
        {"@" + g["glyph"][2:] for g in font.values() if g["kind"].startswith("odd")}
    missing_codes = sorted(c for c in all_codes if c not in keys_t)
    assert not missing_10b, missing_10b
    assert not missing_codes, missing_codes
    assert seen_ids == {r["id"] for r in insts} and len(seen_ids) == len(insts)
    coverage = dict(corpus10b_units=len(raw_units), corpus10b_units_covered=len(raw_units) - len(missing_10b),
                    at_codes=len(all_codes), at_codes_covered=len(all_codes) - len(missing_codes),
                    zl_body_codes=len(zl_body), zl_comment_codes=sorted(set(zl_comment) - set(zl_body)),
                    font_odd=sum(1 for g in font.values() if g["kind"].startswith("odd")),
                    atlas_types=len(types), instances=len(insts), instances_in_exactly_one_atomic_type=len(seen_ids),
                    placeholders=[x["t"] for x in types if x["placeholder"]],
                    no_instances=[x["t"] for x in types if "no-instances" in x["flags"]],
                    no_font_glyph=[x["t"] for x in types if "no-font-glyph" in x["flags"]])

    # ---------------- write
    page_meta = []
    hand_pg = collections.defaultdict(collections.Counter)
    for ln in lines:
        hand_pg[ln["pg"]][(ln["hd"], ln["se"], ln["cu"])] += sum(len(w) for w in ln["words"])
    for p in pages:
        (hd, se, cu), _ = hand_pg[p].most_common(1)[0]
        page_meta.append(dict(hand=hd, section=se, currier=cu, glyphs=base["heat"][pidx[p]]))
    index = dict(version="115.1", label="Symbol Atlas (round 115): every glyph type, located instances, usage",
                 warning=WARNING, pages=pages, page_meta=page_meta, hands=hands, sections=sections, hygiene=HYG,
                 n_lines=n_lines, n_glyphs=base["n"], types=types, coverage=coverage,
                 source="corpus 10b voynich_all; data112/glyph_instances; font v3; ZL3b")
    L.dump(OUT / "index.json", index)
    for key, d in inst_files.items():
        L.dump(OUT / "inst" / f"{key}.json", d)

    def usage_rec(g, u, key):
        return dict(key=key, t=g, n=u["n"], word_pos={k: u["word_pos"].get(k, 0) for k in ("start", "middle", "end", "alone")},
                    word_pos_base={k: base["word_pos"].get(k, 0) for k in ("start", "middle", "end", "alone")},
                    line_pos=dict(labels=LINE_POS, counts=u["line_pos"], base=base["line_pos"]),
                    line_initial=u["line_initial"], line_final=u["line_final"], lines=n_lines,
                    para=dict(labels=PARA, counts=u["para"], base=base["para"]),
                    heat=u["heat"], heat_base=base["heat"],
                    by_hand=dict(u["by_hand"]), by_section=dict(u["by_section"]), by_currier=dict(u["by_currier"]),
                    base_hand=dict(base["by_hand"]), base_section=dict(base["by_section"]),
                    base_currier=dict(base["by_currier"]),
                    left=u["left"].most_common(20), right=u["right"].most_common(20),
                    words=[[w, n, word_occ.get(w, [])] for w, n in u["words"].most_common(50)])

    for x in types:
        g = x["t"]
        if x["kind"] == "compound" or g not in U:
            continue
        L.dump(OUT / "usage" / f"{x['key']}.json", usage_rec(g, U[g], x["key"]))
    aidx = {g: i for i, g in enumerate(alphabet)}
    sidx = {s: i for i, s in enumerate(sections)}
    corpus = dict(alphabet=alphabet, sections=sections, pages=pages,
                  lines=[[pidx[ln["pg"]], ln.get("pp", -1), ln["hd"], ln["cu"], sidx[ln["se"]],
                          [[aidx[g] for g in w] for w in ln["words"]]] for ln in lines if ln["words"]],
                  note="corpus 10b voynich_all in the glyph alphabet; para_pos -1 = not a paragraph line")
    L.dump(OUT / "corpus.json", corpus)
    L.dump(L.RES / "atlas_coverage.json", coverage, indent=1)
    L.log("1150_atlas", f"types {len(types)}; coverage {json.dumps(coverage)[:400]}")


if __name__ == "__main__":
    main()
