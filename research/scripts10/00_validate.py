#!/usr/bin/env python3
"""Round 10 foundation validation.  Run after scripts10/01_build_corpora10.py.

Writes results10/foundation_validation.json   assertions, lift tables, bootstrap CIs,
                                              before/after numbers, word-length tables
       results10/lift_tables.md               the lift tables in readable form

Every assertion is executed and recorded; the script exits non-zero if any fails.
Seeds: null shuffles seed0=1000 (30 seeds per kind), bootstrap seed0=5000 (200 draws).
Reads data/ and results/ read-only (sys.dont_write_bytecode keeps scripts/ untouched).
"""
import collections
import json
import multiprocessing as mp
import pathlib
import re
import sys

sys.dont_write_bytecode = True
BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib10 as L

OUT = BASE / "results10"
N_SEEDS = 30
N_BOOT = 200
MAIN = ["voynich_all", "voynich_running", "latin_bede", "latin_caesar", "italian_dante", "italian_prose"]
KINDS = ["within_line", "within_page", "global", "glyph_within_word"]
ENGLISH = ("the", "and", "of", "to")
FORBIDDEN = ("gutenberg", "ebook", "project", "license", "licence", "copyright", "wikisource",
             "library", "transcriber", "http", "www")

CHECKS = []


def check(name, ok, detail=None):
    CHECKS.append({"name": name, "passed": bool(ok), "detail": detail})
    print(("PASS " if ok else "FAIL ") + name + ("" if detail is None else f"  {json.dumps(detail, ensure_ascii=False)[:300]}"))


def r(x, n=4):
    return None if x is None else round(float(x), n)


def main():
    res = {"n_seeds": N_SEEDS, "n_boot": N_BOOT}
    corp = {name: L.load_corpus(name) for name in MAIN}
    meta = L.load_meta()
    N = meta["matched_token_count"]

    # ---------------------------------------------------------------- A. corpus content
    eng = {}
    for name in ("latin_bede", "latin_caesar"):
        for label, words in (("matched", [t["w"] for t in corp[name]]),
                             ("full", [w for ln in L.load_full_text(name) for w in ln["w"]])):
            c = collections.Counter(words)
            share = sum(c[w] for w in ENGLISH) / len(words)
            eng[f"{name}:{label}"] = {"share": share, "counts": {w: c[w] for w in ENGLISH}, "tokens": len(words)}
            check(f"english stopword share < 0.2% in {name} ({label})", share < 0.002, r(share, 6))
    old_caesar = json.load(open(BASE / "data" / "caesar_words.json"))
    c = collections.Counter(old_caesar)
    eng["OLD data/caesar_words.json (used as Latin in rounds 1-9)"] = {
        "share": sum(c[w] for w in ENGLISH) / len(old_caesar), "tokens": len(old_caesar)}
    res["english_stopword_share"] = eng

    forb = {}
    for name in L.LANGUAGE_CORPORA:
        full_words = [w for ln in L.load_full_text(name) for w in ln["w"]]
        hits = collections.Counter(w for w in full_words for f in FORBIDDEN if f in w)
        forb[name] = dict(hits)
        check(f"no boilerplate token ({'/'.join(FORBIDDEN)}) in {name} (full text)", not hits, dict(hits))
        letters = set("".join(full_words))
        check(f"{name} tokens are pure lowercase a-z", letters <= set("abcdefghijklmnopqrstuvwxyz"), "".join(sorted(letters)))
    res["forbidden_token_hits"] = forb

    # 'canto': the task asks that no control token contain "canto".  That cannot hold
    # literally for Dante, where canto / cantor / accanto are ordinary words of the poem.
    # What is tested instead: no canto HEADING survives.
    canto = {}
    for name in L.LANGUAGE_CORPORA:
        lines = L.load_full_text(name)
        hits = [ln["w"] for ln in lines if any("canto" in w for w in ln["w"])]
        heading = [ws for ws in hits if len(ws) <= 4 and ws[0] in ("inferno", "purgatorio", "paradiso")]
        roman_after = [ws for ws in hits for a, b in zip(ws, ws[1:])
                       if a == "canto" and re.fullmatch(r"[ivxl]+", b) and b not in ("i", "vi", "li")]
        canto[name] = {"tokens_containing_canto": sum(1 for ws in hits for w in ws if "canto" in w),
                       "forms": dict(collections.Counter(w for ws in hits for w in ws if "canto" in w).most_common(12)),
                       "heading_like_lines": len(heading) + len(roman_after),
                       "example_lines": [" ".join(ws) for ws in hits[:4]]}
        check(f"no canto heading line in {name}", not heading and not roman_after, canto[name]["heading_like_lines"])
        if canto[name]["tokens_containing_canto"]:
            # literal reading of the rule; fails where canto/cantor/cantores are real words of the text
            check(f"LITERAL 'no token contains canto' in {name} (documented: the hits are ordinary words, not headings)",
                  False, canto[name]["forms"])
        else:
            check(f"no token containing 'canto' in {name}", True, 0)
    res["canto_check"] = canto

    dante_full = [w for ln in L.load_full_text("italian_dante") for w in ln["w"]]
    dc = collections.Counter(dante_full)
    old_dante = json.load(open(BASE / "data" / "dante_words.json"))
    oc = collections.Counter(old_dante)
    raw = (BASE / "data" / "dante.txt").read_text(encoding="utf-8", errors="replace")
    raw = raw[re.search(r"\*\*\* START OF.*?\*\*\*", raw, re.S).end():re.search(r"\*\*\* END OF", raw).start()]
    old_tok = re.findall(r"[a-zàèéìòù]+", raw.lower().replace("j", "i").replace("v", "u"))
    damaged = sum(1 for w in old_tok if any(ch not in "abcdefghilmnopqrstu" for ch in w))
    res["dante"] = {
        "first_line_new": " ".join(L.load_full_text("italian_dante")[0]["w"]),
        "first_words_old": " ".join(old_dante[:16]),
        "new_counts": {w: dc[w] for w in ("mezzo", "piu", "meo", "pi", "sanza", "perche", "cosi")},
        "old_counts": {w: oc[w] for w in ("mezzo", "piu", "meo", "pi", "sanza", "perche", "cosi")},
        "new_tokens_with_z": sum(v for w, v in dc.items() if "z" in w),
        "old_tokens_with_z": sum(v for w, v in oc.items() if "z" in w),
        "old_tokens_damaged_by_letter_deletion": damaged, "old_tokens_total": len(old_tok),
        "old_damaged_share": damaged / len(old_tok),
        "old_boilerplate_tokens": {w: oc[w] for w in ("canto", "inferno", "purgatorio", "paradiso", "grave", "uml")},
        "new_same_tokens": {w: dc[w] for w in ("canto", "inferno", "purgatorio", "paradiso", "grave", "uml")},
    }
    check("dante contains z tokens", res["dante"]["new_tokens_with_z"] > 1000, res["dante"]["new_tokens_with_z"])
    check("dante: mezzo and piu present (folded, not deleted)", dc["mezzo"] > 0 and dc["piu"] > 0 and dc["pi"] == 0,
          res["dante"]["new_counts"])
    check("dante first line is 'nel mezzo del cammin di nostra vita'",
          res["dante"]["first_line_new"] == "nel mezzo del cammin di nostra vita")
    check("italian_prose contains z tokens", any("z" in t["w"] for t in corp["italian_prose"]))

    # ---------------------------------------------------------------- B. Voynich reproduction
    va, vr = corp["voynich_all"], corp["voynich_running"]
    r1 = json.load(open(BASE / "data" / "corpus.json"))
    base = json.load(open(BASE / "results" / "baseline_stats.json"))
    check("voynich_all token count == 38765", len(va) == 38765, len(va))
    check("voynich_all words identical to round 1 data/corpus.json", [t["w"] for t in va] == [x["word"] for x in r1])
    check("voynich_all glyphs identical to round 1 tokenization", [t["u"] for t in va] == [x["glyphs"] for x in r1])
    h1, h2, h3 = L.H1(va), L.H2(va), L.H3(va)
    res["voynich_all_entropy"] = {"H1": h1, "H2": h2, "H3": h3, "round1": {k: base[k] for k in
                                  ("H1_unigram_bits", "H2_cond_bigram_bits", "H3_cond_trigram_bits", "tokens_glyphs")}}
    check("voynich_all H2 reproduces round 1 (2.62; 2.622 to 3 dp)", round(h2, 2) == 2.62 and abs(h2 - base["H2_cond_bigram_bits"]) < 6e-4, r(h2, 5))
    check("voynich_all H1/H3 reproduce round 1", abs(h1 - base["H1_unigram_bits"]) < 6e-4 and abs(h3 - base["H3_cond_trigram_bits"]) < 6e-4, [r(h1, 5), r(h3, 5)])
    check("voynich_all glyph count == 166388", sum(len(t["u"]) for t in va) == 166388)
    sys.path.insert(0, str(BASE / "scripts"))
    import vstats  # round 1 definitions, read-only
    st = L.unit_stream(va)
    d = max(abs(L.unigram_entropy(st) - vstats.unigram_entropy(st)),
            abs(L.bigram_conditional_entropy(st) - vstats.bigram_conditional_entropy(st)),
            abs(L.trigram_conditional_entropy(st) - vstats.trigram_conditional_entropy(st)))
    check("lib10 entropies equal scripts/vstats.py on the same stream", d < 1e-9, d)
    oe = sum(L.one_edit(a["u"], b["u"]) for a, b in zip(va, va[1:])) / (len(va) - 1)
    check("lib10.one_edit equals the vstats near-duplicate definition (rate over voynich_all)",
          abs(oe - vstats.near_duplicate_rate([t["u"] for t in va])) < 1e-12, r(oe, 5))

    raw_v = L.load_corpus("voynich_raw")
    check("voynich_raw has 39018 records, 253 not pure a-z", len(raw_v) == 39018 and sum(1 for t in raw_v if not t["ok"]) == 253)
    check("voynich_running has paragraph text only", all(t["lt"] == "paragraph" for t in vr) and len(vr) == N, len(vr))
    check("voynich_all: removed label/circle/radius tokens == 3892", sum(1 for t in va if t["lt"] != "paragraph") == 3892)
    # brk correctness: recompute from voynich_raw independently
    def expected_brk(keep):
        out, pending, prev = [], False, None
        for t in raw_v:
            if keep(t):
                out.append(pending and prev == t["pg"])
                pending, prev = False, t["pg"]
            else:
                pending = True
        return out
    check("voynich_all brk flags mark every dropped-token gap", [t["brk"] for t in va] == expected_brk(lambda t: t["ok"]),
          sum(t["brk"] for t in va))
    check("voynich_running brk flags mark every removed-record gap",
          [t["brk"] for t in vr] == expected_brk(lambda t: t["ok"] and t["lt"] == "paragraph"), sum(t["brk"] for t in vr))
    m1 = L.pair_mask(vr, 1)
    bad = sum(1 for i in range(len(vr) - 1) if m1[i] and (vr[i + 1]["brk"] or vr[i]["pg"] != vr[i + 1]["pg"]))
    m5 = L.pair_mask(vr, 5)
    bad5 = sum(1 for i in range(len(vr) - 5) if m5[i] and (any(vr[j]["brk"] for j in range(i + 1, i + 6)) or vr[i]["pg"] != vr[i + 5]["pg"]))
    check("pair_mask never bridges a brk or a page change (d=1, d=5)", bad == 0 and bad5 == 0, [int(m1.sum()), int(m5.sum())])
    res["voynich_counts"] = meta["log"]["voynich"]

    # ---------------------------------------------------------------- C. structure matching
    sk = sorted(n for p in L.skeleton_of(vr) for n, _ in p["lines"])
    pgs = sorted(len(p) for p in L.page_units(vr))
    struct = {}
    for name in L.LANGUAGE_CORPORA:
        t = corp[name]
        ok = (len(t) == N and sorted(n for p in L.skeleton_of(t) for n, _ in p["lines"]) == sk
              and sorted(len(p) for p in L.page_units(t)) == pgs)
        nat = L.load_corpus(name, seg="natural")
        nl = [len(x) for x in L.line_units(nat)]
        struct[name] = {"tokens": len(t), "pseudo_lines": len(L.line_units(t)), "pseudo_pages": len(L.page_units(t)),
                        "natural_lines": len(nl), "natural_pages": len(L.page_units(nat)),
                        "natural_mean_words_per_line": r(sum(nl) / len(nl), 2), "types": len({x["w"] for x in t})}
        check(f"{name}: token count, words-per-line and tokens-per-page multisets equal voynich_running", ok, struct[name])
        check(f"{name}: no brk flags, all words non-empty", not any(x["brk"] for x in t) and all(x["w"] and x["u"] == list(x["w"]) for x in t))
    struct["voynich_running"] = {"tokens": len(vr), "lines": len(L.line_units(vr)), "pages": len(L.page_units(vr)),
                                 "mean_words_per_line": r(len(vr) / len(L.line_units(vr)), 2), "types": len({x["w"] for x in vr})}
    struct["voynich_all"] = {"tokens": len(va), "lines": len(L.line_units(va)), "pages": len(L.page_units(va)),
                             "types": len({x["w"] for x in va})}
    res["structure"] = struct
    bl, cl = set("".join(t["w"] for t in corp["latin_bede"])), set("".join(t["w"] for t in corp["latin_caesar"]))
    res["latin_orthography"] = {
        "bede_letters": "".join(sorted(bl)), "caesar_letters": "".join(sorted(cl)),
        "bede_v_share_of_letters": sum(t["w"].count("v") for t in corp["latin_bede"]) / sum(len(t["w"]) for t in corp["latin_bede"]),
        "caesar_v_share_of_letters": sum(t["w"].count("v") for t in corp["latin_caesar"]) / sum(len(t["w"]) for t in corp["latin_caesar"]),
        "H2_natural": {n: L.H2(corp[n]) for n in ("latin_bede", "latin_caesar")},
        "H2_folded_uv": {n: L.H2(L.fold_latin_uv(corp[n])) for n in ("latin_bede", "latin_caesar")},
    }
    fb = L.load_corpus("latin_caesar", latin_fold=True)
    check("fold_latin_uv removes v and j", not any(("v" in t["w"] or "j" in t["w"]) for t in fb))

    # ---------------------------------------------------------------- D. machinery unit tests
    def bags(tokens, key):
        return [sorted(tokens[i]["w"] for i in g) for g in L.groups(tokens, key)]
    s_line, s_page = L.shuffle_tokens(vr, "within_line", 7), L.shuffle_tokens(vr, "within_page", 7)
    s_glob, s_gly = L.shuffle_tokens(vr, "global", 7), L.shuffle_tokens(vr, "glyph_within_word", 7)
    check("within_line shuffle keeps every line's word bag and changes order",
          bags(s_line, "ln") == bags(vr, "ln") and [t["w"] for t in s_line] != [t["w"] for t in vr])
    check("within_page shuffle keeps every page's word bag, not every line's",
          bags(s_page, "pg") == bags(vr, "pg") and bags(s_page, "ln") != bags(vr, "ln"))
    check("global shuffle keeps the corpus word bag, not every page's",
          sorted(t["w"] for t in s_glob) == sorted(t["w"] for t in vr) and bags(s_glob, "pg") != bags(vr, "pg"))
    check("glyph shuffle keeps each word's unit multiset and the word order",
          all(sorted(a["u"]) == sorted(b["u"]) for a, b in zip(s_gly, vr)))
    check("shuffles keep all metadata in place",
          all(all(a[k] == b[k] for k in L.META_KEYS) for a, b in zip(s_page, vr)))
    check("shuffles are deterministic per seed", [t["w"] for t in L.shuffle_tokens(vr, "within_page", 7)] == [t["w"] for t in s_page]
          and [t["w"] for t in L.shuffle_tokens(vr, "within_page", 8)] != [t["w"] for t in s_page])
    lc = corp["latin_caesar"]
    enc, key = L.substitution_encrypt(lc, seed=1)
    a, b = L.metric_suite(lc, dmax=3), L.metric_suite(enc, dmax=3)
    dmax_ = max(abs(a[k] - b[k]) for k in a)
    check("substitution encryption is a bijection and leaves every metric unchanged",
          len(set(key.values())) == len(key) and dmax_ < 1e-9 and [t["w"] for t in enc] != [t["w"] for t in lc], dmax_)
    bo = L.boustrophedon(lc)
    check("boustrophedon changes the text and is its own inverse",
          [t["w"] for t in bo] != [t["w"] for t in lc] and [t["w"] for t in L.boustrophedon(bo)] == [t["w"] for t in lc])
    first_page = L.page_units(lc)[0]
    lines0 = L.groups([lc[i] for i in first_page], "ln")
    l1 = [first_page[j] for j in lines0[1]]
    check("boustrophedon reverses line 2 of page 1 (words and letters), leaves line 1",
          [bo[i]["w"] for i in l1] == [lc[i]["w"][::-1] for i in reversed(l1)]
          and [bo[first_page[j]]["w"] for j in lines0[0]] == [lc[first_page[j]]["w"] for j in lines0[0]])
    ld = corp["italian_dante"]
    for mode, kw in (("alternating", {}), ("running", {"run_len": 5}), ("keyed", {"key": "aabab"}), ("random", {"seed": 3})):
        il = L.interleave(lc[:5000], ld[:5000], mode=mode, **kw)
        wa = [t["w"] for t in il if t["src"] == "a"]
        wb = [t["w"] for t in il if t["src"] == "b"]
        ok = wa == [t["w"] for t in lc[:len(wa)]] and wb == [t["w"] for t in ld[:len(wb)]] and min(len(wa), len(wb)) > 2000
        if mode == "alternating":
            ok = ok and [t["src"] for t in il[:6]] == list("ababab")
        if mode == "running":
            ok = ok and "".join(t["src"] for t in il[:12]) == "aaaaabbbbbaa"
        if mode == "keyed":
            ok = ok and "".join(t["src"] for t in il[:10]) == "aababaabab"
        check(f"interleave({mode}) preserves each source stream in order", ok, [len(wa), len(wb)])
    rv = L.ludling(L.ludling(lc, L.reverse_units), L.reverse_units)
    check("ludling hook: reverse twice is identity; pig-latin changes every word",
          [t["w"] for t in rv] == [t["w"] for t in lc] and all(x["w"] != y["w"] for x, y in zip(L.ludling(lc[:500], L.pig_latin_units), lc[:500])))
    mg = L.merge_uncertain_spaces(vr)
    check("merge_uncertain_spaces keeps the glyph stream and reduces the token count",
          "".join(t["w"] for t in mg) == "".join(t["w"] for t in vr) and len(mg) < len(vr), [len(vr), len(mg)])

    # ---------------------------------------------------------------- E. nulls, lifts, CIs
    pool = mp.get_context("fork").Pool(min(16, mp.cpu_count()))
    lifts = {}
    for name in MAIN:
        lifts[name] = {}
        for kind in KINDS:
            lifts[name][kind] = L.null_dist(L.metric_suite, corp[name], kind, n_seeds=N_SEEDS, seed0=1000, pool=pool)
            print(f"null done: {name} {kind}", flush=True)
    res["lift_tables"] = lifts
    metrics = list(lifts["voynich_all"]["within_page"].keys())
    check(f"lift tables: {len(MAIN)} corpora x {len(KINDS)} nulls x {len(metrics)} metrics, n_seeds >= 30",
          all(lifts[n][k][m]["n_seeds"] >= 30 for n in MAIN for k in KINDS for m in metrics), len(metrics))

    boots = {}
    for name in MAIN:
        boots[name] = L.page_block_bootstrap_ci(L.metric_suite, corp[name], n_boot=N_BOOT, seed0=5000, pool=pool)
        print(f"bootstrap done: {name}", flush=True)
    res["page_block_bootstrap_ci"] = boots

    # calibration: a corpus that IS a shuffle must look like its own null
    calib = {}
    cal_metrics = ["H2", "one_edit_adjacent_rate", "repeated_bigram_share", "next_word_cond_entropy", "mi_d01", "mi50_d01", "mi50_d05"]
    for name in ("voynich_running", "latin_caesar"):
        for kind in ("within_page", "within_line"):
            sh = L.shuffle_tokens(corp[name], kind, 777)
            nd = L.null_dist(L.metric_suite, sh, kind, n_seeds=N_SEEDS, seed0=2000, pool=pool)
            zs = {m: r(nd[m]["z"], 2) for m in cal_metrics}
            calib[f"{name}:{kind}"] = zs
            check(f"calibration: {kind}-shuffled {name} is inside its own {kind} null (|z| < 4)",
                  all(abs(z) < 4 for z in zs.values() if z is not None), zs)
    res["null_calibration"] = calib

    # sensitivity: real languages must be far outside their shuffle null on the new metric
    for name in L.LANGUAGE_CORPORA:
        z = lifts[name]["within_page"]["next_word_cond_entropy"]["z"]
        zl = lifts[name]["within_line"]["next_word_cond_entropy"]["z"]
        check(f"sensitivity: {name} next-word conditional entropy far below within-page and within-line null (z < -10)",
              z < -10 and zl < -10, [r(z, 1), r(zl, 1)])

    # saturation demonstration: legacy metric vs replacement
    sat = {}
    for name in MAIN:
        lg = lifts[name]["within_page"]["legacy_neighbor_div_median"]
        nw = lifts[name]["within_page"]["next_word_cond_entropy"]
        sat[name] = {"legacy_real": r(lg["real"]), "legacy_null_mean": r(lg["null_mean"]), "legacy_null_sd": r(lg["null_sd"], 5),
                     "legacy_null_max": r(lg["null_max"]),
                     "nwce_real": r(nw["real"]), "nwce_null_mean": r(nw["null_mean"]), "nwce_null_sd": r(nw["null_sd"], 5),
                     "nwce_z": r(nw["z"], 1), "nwce_ratio": r(nw["ratio"]), "nwce_null_max": r(nw["null_max"]),
                     "word_entropy_ceiling": r(L.unigram_entropy([t["w"] for t in corp[name]]))}
    mg_null = L.null_dist(L.metric_suite, mg, "within_page", n_seeds=N_SEEDS, seed0=1000, pool=pool)
    sat["voynich_running_uncertain_spaces_joined"] = {
        "tokens": len(mg),
        "legacy_real": r(mg_null["legacy_neighbor_div_median"]["real"]),
        "legacy_null_mean": r(mg_null["legacy_neighbor_div_median"]["null_mean"]),
        "nwce_real": r(mg_null["next_word_cond_entropy"]["real"]),
        "nwce_null_mean": r(mg_null["next_word_cond_entropy"]["null_mean"]),
        "nwce_null_sd": r(mg_null["next_word_cond_entropy"]["null_sd"], 5),
        "nwce_z": r(mg_null["next_word_cond_entropy"]["z"], 1), "nwce_ratio": r(mg_null["next_word_cond_entropy"]["ratio"]),
        "mi50_d01_z": r(mg_null["mi50_d01"]["z"], 1)}
    res["saturation"] = sat
    res["uncertain_spaces_joined_lift_within_page"] = mg_null
    vs = sat["voynich_running"]
    check("legacy neighbor diversity saturates: Voynich within-page shuffles sit at the 1.0 ceiling",
          vs["legacy_null_mean"] > 0.999, [vs["legacy_null_mean"], vs["legacy_null_sd"]])
    check("legacy neighbor diversity saturates: joining uncertain spaces puts real Voynich at 1.0",
          sat["voynich_running_uncertain_spaces_joined"]["legacy_real"] >= 0.999, sat["voynich_running_uncertain_spaces_joined"]["legacy_real"])
    check("replacement does not saturate: null varies, sits below the word-entropy ceiling, real is separated from it "
          "for every corpus, also with uncertain spaces joined",
          all(sat[n]["nwce_null_sd"] > 0 and sat[n]["nwce_null_max"] < sat[n]["word_entropy_ceiling"] - 1
              and abs(sat[n]["nwce_z"]) > 5 for n in MAIN)
          and abs(sat["voynich_running_uncertain_spaces_joined"]["nwce_z"]) > 5,
          {n: sat[n]["nwce_z"] for n in MAIN})
    pool.close()
    pool.join()

    # ---------------------------------------------------------------- F. descriptive tables
    res["word_length_distribution"] = {n: L.word_length_distribution(corp[n]) for n in MAIN}
    res["hapax_share"] = {n: L.hapax_share(corp[n]) for n in MAIN}

    # before/after: old numbers recomputed with lib10 on the OLD files, next to the clean corpora
    old = json.load(open(BASE / "data" / "corpora2.json"))
    def old_tokens(k):
        return [dict(t, brk=False, pg=t["pg"] or "one_page") for t in old[k]["tokens"]]
    before = {}
    for k in ("voynich", "latin", "italian", "shuffled"):
        t = old_tokens(k)
        before[k] = {"tokens": len(t), "H2": L.H2(t), "mean_word_len": L.mean_word_length(t),
                     "legacy_neighbor_div_median": L.legacy_neighbor_diversity_median(t),
                     "next_word_cond_entropy": L.next_word_cond_entropy(t), "type_token_ratio": L.type_token_ratio(t),
                     "mean_words_per_line": len(t) / len(L.line_units(t)), "pages": len(L.page_units(t))}
    solver = json.load(open(BASE / "results" / "solver_results.json"))
    before["quoted"] = {"latin_H2": 3.48, "latin_mean_word_len": 6.13, "voynich_H2": 2.62, "voynich_mean_word_len": 4.29,
                        "neighbor_div_voynich": 0.972, "neighbor_div_latin": 0.900, "neighbor_div_italian": 0.811,
                        "solver_controlA_H2": solver["controlA_stats"]["H2_cond_bigram_bits"],
                        "solver_controlA_mean_word_len": solver["controlA_stats"]["mean_word_len"]}
    after = {}
    for n in MAIN:
        wp = lifts[n]["within_page"]
        after[n] = {"tokens": len(corp[n]), "H2": wp["H2"]["real"], "mean_word_len": wp["mean_word_len"]["real"],
                    "legacy_neighbor_div_median": wp["legacy_neighbor_div_median"]["real"],
                    "legacy_neighbor_div_median_null_mean": wp["legacy_neighbor_div_median"]["null_mean"],
                    "next_word_cond_entropy": wp["next_word_cond_entropy"]["real"],
                    "nwce_null_mean": wp["next_word_cond_entropy"]["null_mean"], "nwce_null_sd": wp["next_word_cond_entropy"]["null_sd"],
                    "nwce_ratio": wp["next_word_cond_entropy"]["ratio"], "nwce_z": wp["next_word_cond_entropy"]["z"],
                    "type_token_ratio": wp["type_token_ratio"]["real"]}
    for n in ("latin_bede", "latin_caesar"):
        after[n]["H2_folded_uv"] = res["latin_orthography"]["H2_folded_uv"][n]
    for n in L.LANGUAGE_CORPORA:
        nat = L.load_corpus(n, seg="natural")
        after[n]["legacy_neighbor_div_median_natural_seg"] = L.legacy_neighbor_diversity_median(nat)
        after[n]["next_word_cond_entropy_natural_seg"] = L.next_word_cond_entropy(nat)
    res["before_after"] = {"before_old_corpora_recomputed": before, "after_clean_corpora": after}

    res["checks"] = CHECKS
    expected_fail = [c for c in CHECKS if not c["passed"] and c["name"].startswith("LITERAL")]
    real_fail = [c for c in CHECKS if not c["passed"] and not c["name"].startswith("LITERAL")]
    res["summary"] = {"checks": len(CHECKS), "passed": sum(c["passed"] for c in CHECKS),
                      "failed": [c["name"] for c in real_fail],
                      "documented_unsatisfiable": [c["name"] for c in expected_fail]}
    OUT.mkdir(exist_ok=True)
    with open(OUT / "foundation_validation.json", "w") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)

    # ---------------------------------------------------------------- readable lift tables
    show = [m for m in metrics if not m.startswith("mi")] + ["mi_d01", "mi_d02", "mi_d05", "mi_d10", "mi_d20",
                                                             "mi50_d01", "mi50_d02", "mi50_d03", "mi50_d05", "mi50_d10", "mi50_d20"]
    lines = ["# Round 10 lift tables", "",
             f"real value vs shuffle null, {N_SEEDS} seeds per null (seeds 1000..{1000 + N_SEEDS - 1}). "
             "ratio = real / null mean. z = (real - null mean) / null sd; '-' where the shuffle cannot change the statistic.",
             "Language controls use the Voynich-matched pseudo-lines and pseudo-pages. Full tables (all distances) are in foundation_validation.json.", ""]
    for kind in KINDS:
        lines += [f"## Null: {kind}", ""]
        for m in show:
            lines += [f"### {m}", "", "| corpus | real | null mean | null sd | ratio | z |", "|---|---|---|---|---|---|"]
            for n in MAIN:
                x = lifts[n][kind][m]
                z = "-" if x["z"] is None else f"{x['z']:+.1f}"
                ratio = "-" if x["ratio"] is None else f"{x['ratio']:.4f}"
                lines.append(f"| {n} | {x['real']:.4f} | {x['null_mean']:.4f} | {x['null_sd']:.4f} | {ratio} | {z} |")
            lines.append("")
    (OUT / "lift_tables.md").write_text("\n".join(lines))

    print(json.dumps(res["summary"], indent=1))
    if real_fail:
        sys.exit(1)


if __name__ == "__main__":
    main()
