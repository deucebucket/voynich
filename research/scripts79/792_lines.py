#!/usr/bin/env python3
"""Round 79 cross-break / closed-line table (prereg scripts79/PREREG79_ISOLATING_PROFILE.md).

Round 70's S0 test (scripts70/701_edge_stripped.run_corpus, ops=["S0"]): G = MI(last unit of a
line's last word, first unit of the next line's first word), within-page permutation null, matched
within-line reference (10 draws).  Texts: Voynich, Tang poems in pinyin, Truyen Kieu (viet_tone),
round-70 real-line prose (herbarium_de, pittura_it, pliny_la), and Kieu with lines permuted
within page (negative control).  Each text truncated to at most 3,300 breaks.
-> results79/lines.json
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, random, pathlib, importlib
from multiprocessing import Pool

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts70"))
R70 = importlib.import_module("701_edge_stripped")
K = R70.K
R70.STRIP_OPS = []          # only S0 is run here; the stripped-test Holm family is not used
RES = BASE / "results79"
RES.mkdir(exist_ok=True)
LIN = BASE / "data79" / "lines"
MAX_BREAKS = 3300
N_PERM = 500
PAGE_LINES = 40


def tokens_from_lines(lines, name, par_by_page=False):
    toks, k, prev_par = [], -1, None
    for i, ln in enumerate(lines):
        pg = f"p{i // PAGE_LINES}"
        par = f"{pg}" if par_by_page else ln["par"]
        new_par = par != prev_par or i % PAGE_LINES == 0
        prev_par = par
        for j, u in enumerate(ln["words"]):
            pi = new_par and j == 0
            if pi:
                k += 1
            toks.append({"w": "".join(u), "u": list(u), "pg": pg, "ln": f"{name}:{i}", "pi": pi,
                         "par": f"P{k}", "lt": "paragraph", "cu": None, "hd": None, "se": None, "brk": False})
    return K._finish(toks)


def truncate(tokens):
    br = K.breaks(tokens)
    if len(br) <= MAX_BREAKS:
        return tokens, len(br)
    b = br[MAX_BREAKS - 1][1]
    ln = tokens[b]["ln"]
    end = b
    while end < len(tokens) and tokens[end]["ln"] == ln:
        end += 1
    t = tokens[:end]
    return t, len(K.breaks(t))


def texts():
    tang = json.load(open(LIN / "tang_pinyin.json"))
    kieu = json.load(open(LIN / "kieu_viet_tone.json"))
    rng = random.Random(7950)
    kperm = []
    for p in range(0, len(kieu), PAGE_LINES):
        blk = kieu[p:p + PAGE_LINES]
        rng.shuffle(blk)
        kperm += blk
    return {"voynich": ("voynich", K.control("voynich")),
            "tang_pinyin": ("prose", tokens_from_lines(tang, "tang")),
            "kieu_viet_tone": ("prose", tokens_from_lines(kieu, "kieu", par_by_page=True)),
            "kieu_lines_permuted": ("prose", tokens_from_lines(kperm, "kieuperm", par_by_page=True)),
            "herbarium_de": ("prose", K.control("herbarium_de")),
            "pittura_it": ("prose", K.control("pittura_it")),
            "pliny_la": ("prose", K.control("pliny_la"))}


def job(arg):
    name, kind, toks = arg
    toks, nb = truncate(toks)
    r = R70.run_corpus(toks, kind, n_perm=N_PERM, seed=7001, ref=True, ops=["S0"])
    g = r["ops"]["S0"]["break"]["G"]
    ref = r["ops"]["S0"]["within_ref"]["G"]
    out = {"n_breaks": nb, "G_break": g, "G_within_ref": ref,
           "ratio": g["z"] / ref["z_mean"] if ref["z_mean"] else float("nan"),
           "P_break_z": r["ops"]["S0"]["break"]["P"].get("z"), "P_within_z": r["ops"]["S0"]["within_ref"]["P"]["z_mean"],
           "W_break_z": r["ops"]["S0"]["break"]["W"].get("z"), "W_within_z": r["ops"]["S0"]["within_ref"]["W"]["z_mean"]}
    print(name, nb, round(g["z"], 2), round(ref["z_mean"], 2), flush=True)
    return name, out


def main():
    T = texts()
    jobs = [(n, k, t) for n, (k, t) in T.items()]
    with Pool(2) as pool:
        res = dict(pool.imap_unordered(job, jobs))
    K.jdump({"max_breaks": MAX_BREAKS, "n_perm": N_PERM, "texts": res}, RES / "lines.json")


if __name__ == "__main__":
    main()
