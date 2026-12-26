#!/usr/bin/env python3
"""Round 28 step 3: Glen Claston's v101 transliteration as a second reference (PREREG28 Q4).

1. Pair every EVA gallows of the ZL file with the v101 code GC wrote for it: lines with the same
   locus and the same number of words (both files split at '.' and ','); inside a word, gallows
   paired in order when both sides have the same number of them.
2. Book-wide ZL letter x v101 code table (all locus types).
3. On corpus-10b running text: the Q2/Q3 tests with the v101 code as the outcome, per ZL letter.
Writes results28/v101_pairs.json (one record per paired running-text gallows), results28/v101.json.
"""
import collections
import json
import multiprocessing as mp
import sys

import common28 as C
import common_ivtff as I

sys.path.insert(0, str(C.BASE / "scripts10"))
import lib10 as L  # noqa: E402

# v101 codes drawn as tall-stemmed loop glyphs (alphabet tables v101a/v101b on voynich.nu).  Bench
# (c...h) versions are the upper-case codes.
GC_GALLOWS = set("hWlvH" "kKLV" "gjJGR" "fuUFwr")
BENCH = ("cth", "ckh", "cph", "cfh")
GUNITS = {"k": "k", "t": "t", "p": "p", "f": "f", "cth": "cth", "ckh": "ckh", "cph": "cph", "cfh": "cfh",
          "pch": "p", "tch": "t", "fch": "f"}


def zl_gallows(w):
    out, i = [], 0
    while i < len(w):
        if w[i:i + 3] in BENCH:
            out.append(w[i:i + 3]); i += 3
        elif w[i] in "ktpf":
            out.append(w[i]); i += 1
        else:
            i += 1
    return out


def pair_all():
    gc = I.read_ivtff(C.BASE / I.SRC / "GC2a-n.txt")
    zl = I.read_ivtff(C.BASE / I.SRC / "ZL3b-n.txt")
    table = collections.defaultdict(collections.Counter)
    n_lines = n_lines_ok = 0
    pairs = {}                 # (locus, ZL word index) -> list of (ZL gallows, GC code)
    for loc, (lt, t) in zl.items():
        if loc not in gc:
            continue
        n_lines += 1
        zw, gw = I.words(t), I.words(gc[loc][1])
        if len(zw) != len(gw):
            continue
        n_lines_ok += 1
        for wi, (a, b) in enumerate(zip(zw, gw)):
            za = zl_gallows(a)
            gb = [ch for ch in b if ch in GC_GALLOWS]
            if za and len(za) == len(gb):
                pairs[(loc, wi)] = list(zip(za, gb))
                for x, yv in zip(za, gb):
                    table[x][yv] += 1
    return zl, pairs, table, dict(lines_both=n_lines, lines_same_word_count=n_lines_ok)


def running_rows(zl, pairs):
    """one row per paired gallows of corpus-10b running text, with context"""
    toks = collections.OrderedDict()
    for t in L.load_corpus("voynich_running", version="10b"):
        toks.setdefault(t["ln"], []).append(t)
    pages_maxline = collections.Counter()
    for ln in toks:
        pg, n = ln.split(":")
        pages_maxline[pg] = max(pages_maxline[pg], int(n))
    par_first = {}
    for ln, ts in toks.items():
        for t in ts:
            par_first.setdefault(t["par"], ln)
    rows = []
    for ln, ts in toks.items():
        loc = ln.replace(":", ".")
        if loc not in zl:
            continue
        zw = I.words(zl[loc][1])
        j = 0
        for k_, t in enumerate(ts):
            while j < len(zw) and zw[j] != t["w"]:
                j += 1
            if j >= len(zw):
                break
            pr = pairs.get((loc, j))
            j += 1
            if not pr:
                continue
            gi = [q for q, u in enumerate(t["u"]) if u in GUNITS]
            if len(gi) != len(pr):
                continue
            for (zg, code), q in zip(pr, gi):
                u = t["u"]
                if GUNITS[u[q]] != zg:
                    continue
                nxt = "ch" if u[q] in ("pch", "tch", "fch") else (u[q + 1] if q + 1 < len(u) else "#")
                pg, n = ln.split(":")
                rows.append(dict(page=pg, line=ln, letter=zg, code=code, hand=t["hd"] or "?", cu=t["cu"], word=t["w"],
                                 prev=u[q - 1] if q > 0 else "#", next=nxt,
                                 wpos="alone" if len(u) == 1 else "initial" if q == 0 else "final" if q == len(u) - 1 else "medial",
                                 par_first_line=par_first.get(t["par"]) == ln, line_initial_word=k_ == 0,
                                 line_final_word=k_ == len(ts) - 1, rel_word=k_ / max(1, len(ts) - 1),
                                 rel_line=int(n) / pages_maxline[pg]))
    return rows


BASE_F = [("page", "cat"), ("rel_word", "num"), ("line_initial_word", "cat"), ("line_final_word", "cat"), ("rel_line", "num")]
CTX_F = [("prev", "cat"), ("next", "cat"), ("word", "cat"), ("wpos", "cat"), ("par_first_line", "cat")]
MINC = dict(prev=10, next=10, word=5)


def tests(rows, outcome, pool, letters=C.LETTERS):
    out = {}
    for let in letters:
        rs = [dict(r) for r in rows if r["letter"] == let]
        if not rs:
            continue
        ym = C.merge_rare([r[outcome] for r in rs])
        for r, v in zip(rs, ym):
            r["y"] = v
        res = dict(n=len(rs), classes=dict(collections.Counter(ym)))
        if len(set(ym)) < 2:
            res["skipped"] = "one outcome class"
            out[let] = res
            print(let, res, flush=True)
            continue
        res["Q2_page_pos_over_intercept"] = C.gain_test(rs, "y", BASE_F, None, MINC, pool=pool, global_null=True)
        res["Q2_hand_over_intercept"] = C.gain_test(rs, "y", [("hand", "cat")], None, MINC, pool=pool, global_null=True)
        res["Q3_context_over_base"] = C.gain_test(rs, "y", BASE_F, CTX_F, MINC, pool=pool)
        hands = {}
        for hd in sorted({r["hand"] for r in rs}):
            sub = [r for r in rs if r["hand"] == hd]
            cc = collections.Counter(r["y"] for r in sub)
            if len(sub) >= 60 and sum(1 for v in cc.values() if v >= 10) >= 2:
                hands[hd] = C.gain_test(sub, "y", BASE_F, CTX_F, MINC, pool=pool)
            else:
                hands[hd] = dict(n=len(sub), classes=dict(cc), skipped="n < 60 or fewer than two classes with >= 10")
        res["Q3_within_hand"] = hands
        out[let] = res
        print(let, json.dumps({k: (v if not isinstance(v, dict) or "p" not in v else dict(gain=round(v["gain"], 5), p=v["p"], z=v["z"])) for k, v in res.items() if k != "Q3_within_hand"}),
              {h: (round(v["gain"], 5), v["p"]) if "p" in v else v.get("skipped") for h, v in hands.items()}, flush=True)
    return out


def verdict(res, feature_ok=True, controls_ok=True):
    if "skipped" in res:
        return "not tested (" + res["skipped"] + ")"
    q3 = res["Q3_context_over_base"]["p"]
    nh = sum(1 for v in res["Q3_within_hand"].values() if "p" in v and v["p"] < 0.05)
    q2 = min(res["Q2_page_pos_over_intercept"]["p"], res["Q2_hand_over_intercept"]["p"])
    if not (feature_ok and controls_ok):
        tag = "undetermined (" + ("feature not validated" if not feature_ok else "controls failed") + ")"
    elif q3 < 0.01 and nh >= 2:
        tag = "distinct variant"
    elif q3 >= 0.05 and q2 < 0.01:
        tag = "penmanship"
    else:
        tag = "undetermined"
    return dict(verdict=tag, q3_p=q3, hands_p_lt_05=nh, q2_min_p=q2)


def main():
    zl, pairs, table, stats = pair_all()
    rows = running_rows(zl, pairs)
    C.dump(C.R28 / "v101_pairs.json", dict(note="corpus-10b running-text gallows paired with GC v101 codes; scripts28/283", rows=rows))
    print(stats, len(rows))
    for let in ("k", "t", "p", "f", "cth", "ckh", "cph", "cfh"):
        print(let, table[let].most_common())
    with mp.Pool(C.N_WORKERS) as pool:
        res = tests(rows, "code", pool)
    ver = {let: verdict(r) for let, r in res.items()}
    hand_tab = {let: {hd: dict(collections.Counter(r["code"] for r in rows if r["letter"] == let and r["hand"] == hd))
                      for hd in sorted({r["hand"] for r in rows})} for let in C.LETTERS}
    C.dump(C.R28 / "v101.json", dict(
        source="ledger/sources/voynich_nu_transliterations/GC2a-n.txt (IVTFF 2a of GC's v101), ZL3b-n.txt",
        pairing=stats, n_paired_running=len(rows),
        book_table_all_loci={k: dict(v.most_common()) for k, v in table.items()},
        running_by_letter_hand=hand_tab, tests=res, verdicts_v101_labels=ver))
    print(json.dumps(ver, indent=1))


if __name__ == "__main__":
    main()
