#!/usr/bin/env python3
"""Round 74 Part C (prereg scripts74/PREREG74_BOUNDARY_CORES_CARVING.md): C1 (round-70 S0 on raw
text), C2 (one-glyph boundary F1 + glyph-shuffle null) and h2 under five transliterations (ZL3b,
RF1b, GC2a v101, FG2a FSG, CD2a Currier) and six carvings of EVA (corpus 10b).
Out: results74/partC.json
"""
import sys, re, pathlib, collections, importlib.util
from multiprocessing import Pool
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common74 as K  # noqa: E402

L = K.L
M = K.M
SRC = K.BASE / "ledger" / "sources" / "voynich_nu_transliterations"
FILES = {"ZL3b": ("ZL3b-n.txt", "eva"), "RF1b": ("RF1b-e.txt", "eva"), "GC2a_v101": ("GC2a-n.txt", "char"),
         "FG2a_FSG": ("FG2a-n.txt", "char"), "CD2a_Currier": ("CD2a-n.txt", "char")}
UNREAD = {"eva": set("?*!"), "char": set("?*")}
LINE_RE = re.compile(r"<(f[0-9]+[rv][0-9]*)\.([0-9a-z]+),([^>]*)>\s*(.*)")
RARE = re.compile(r"(@\d+;)")

_spec = importlib.util.spec_from_file_location("r701", str(K.BASE / "scripts70" / "701_edge_stripped.py"))
R70 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R70)
R70.STRIP_OPS = []   # only S0 is run here; round-70's Holm family over stripped ops does not apply

# ------------------------------------------------------------------ EVA carvings
CARVINGS = {
    "E0_round44": ["cth", "ckh", "tch", "pch", "fch", "dch", "sch", "ch", "sh", "qo"],
    "E1_letters": [],
    "E2_r8_S1": ["cth", "ckh", "cph", "cfh", "ch", "sh"],
    "E3_qo_split": ["cth", "ckh", "tch", "pch", "fch", "dch", "sch", "ch", "sh"],
    "E4_i_merged": ["cth", "ckh", "tch", "pch", "fch", "dch", "sch", "iii", "ch", "sh", "qo", "ii"],
    "E5_r8_S3": ["aiin", "cth", "ckh", "cph", "cfh", "iin", "eey", "ch", "sh", "qo"],
}


def carve(word, multi):
    multi = sorted(multi, key=len, reverse=True)   # longest match first
    out = []
    for part in RARE.split(word):
        if not part:
            continue
        if part.startswith("@"):
            out.append(part[:-1])
        elif part == "'":
            out.append(part)
        else:
            out.extend(L._greedy(part, multi))
    return out


# ------------------------------------------------------------------ IVTFF
def read_file(fname):
    rows = []
    for line in open(SRC / fname, encoding="latin-1"):
        m = LINE_RE.match(line.rstrip("\r\n"))
        if not m:
            continue
        rows.append({"pg": m.group(1), "loc": f"{m.group(1)}.{m.group(2)}", "type": m.group(3), "raw": m.group(4)})
    return rows


def clean_text(t):
    t = re.sub(r"<[-~]>", ".", t)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = t.replace("{", "").replace("}", "")
    return t


def units_of(word, kind):
    if kind == "eva":
        return M.tokenize_r1(word)
    out = []
    for part in RARE.split(word):
        if not part:
            continue
        if part.startswith("@"):
            out.append(part[:-1])
        else:
            out.extend(list(part))
    return out


def transliteration_tokens(key):
    fname, kind = FILES[key]
    rows = read_file(fname)
    zl_pi = None
    if key == "RF1b":
        zl_pi = {r["loc"]: ("<%>" in r["raw"] or r["type"].startswith("@")) for r in read_file("ZL3b-n.txt")}
    toks, par, prev_pg = [], -1, None
    for r in rows:
        if len(r["type"]) < 2 or r["type"][1] != "P":
            continue
        pi = zl_pi.get(r["loc"], r["type"].startswith("@")) if zl_pi is not None else (
            "<%>" in r["raw"] or r["type"].startswith("@"))
        if pi or r["pg"] != prev_pg:
            par += 1
        prev_pg = r["pg"]
        words = [w for w in re.split(r"[.,]", clean_text(r["raw"])) if w]
        for j, w in enumerate(words):
            unread = any(c in UNREAD[kind] for c in w)
            u = units_of(w, kind)
            if unread:
                u = u + ["@unread"]     # makes round-51/70 skip any pair using this edge word
            if not u:
                continue
            toks.append({"w": w, "u": u, "pg": r["pg"], "ln": r["loc"], "par": f"P{par}",
                         "pi": bool(pi and j == 0), "lt": "paragraph", "se": "x", "cu": "x", "unread": unread})
    return toks


def stream_words(toks):
    return [t["u"] for t in toks if not t.get("unread")]


def eva10b_tokens(carving):
    toks = L.load_corpus("voynich_running", version="10b")
    out = []
    for t in toks:
        t = dict(t)
        t["u"] = carve(t["w"], CARVINGS[carving])
        if t["u"]:
            out.append(t)
    return out


# ------------------------------------------------------------------ measures
def measure(args):
    label, toks = args
    words = stream_words(toks)
    c2 = K.f1_with_null(words)
    r = R70.run_corpus(toks, "voynich", n_perm=2000, seed=7001, ref=True, ops=["S0"])
    s0 = r["ops"]["S0"]
    c1 = {m: {"break_z": s0["break"][m].get("z"), "break_obs": s0["break"][m].get("obs"),
              "break_p": s0["break"][m].get("p"), "within_z": s0["within_ref"][m]["z_mean"],
              "within_z_sd": s0["within_ref"][m]["z_sd"]} for m in R70.MEASURES}
    g = c1["G"]
    g["ratio"] = g["break_z"] / g["within_z"] if g["within_z"] else float("nan")
    c1_holds = bool(g["break_z"] < 2.0 and g["within_z"] >= 5 and g["ratio"] < 0.25)
    return label, {"n_tokens": len(toks), "n_words_stream": len(words), "n_breaks": r["n_breaks"],
                   "inventory": len({x for w in words for x in w}),
                   "mean_len": float(np.mean([len(w) for w in words])),
                   "h2_cat": K.h2_cat(words), "C1": c1, "C1_holds": c1_holds, "C2": c2}


def main():
    jobs = [(f"translit:{k}", transliteration_tokens(k)) for k in FILES]
    jobs += [(f"carving:{c}", eva10b_tokens(c)) for c in CARVINGS]
    res = {"rows": {}}
    with Pool(3) as pool:
        for label, row in pool.imap_unordered(measure, jobs):
            res["rows"][label] = row
            print(label, row["n_breaks"], round(row["C1"]["G"]["break_z"], 2), round(row["C1"]["G"]["within_z"], 1),
                  row["C1_holds"], round(row["C2"]["f1"], 3), round(row["h2_cat"], 3), flush=True)
    K.jdump(res, K.RES / "partC.json")


if __name__ == "__main__":
    main()
