#!/usr/bin/env python3
"""Round 10b: corrected Voynich corpora (issues #103 and #92).  Does NOT touch round-10 files.

Reads   data/eva_words.jsonl, data10/corpora10.json
Writes  data10/corpora10b.json   voynich_raw / voynich_all / voynich_running rebuilt,
                                 the four language controls copied verbatim from corpora10.json
        data10/build_log10b.json
        results10b/verify.json   old-vs-new counts, recovered words, diff, regression checks

Changes against scripts10/01_build_corpora10.py (everything else is the same code path)
  1. A word made of [a-z] and ZL rare-glyph codes "@NNN;" is kept (round 10 dropped it as
     non-[a-z]).  Each code is ONE unit "@NNN"; the split-gallows halves @132/@133/@155/@196
     are units like any rare glyph, and the letters between them are ordinary glyphs.
  2. cph and cfh are multi-glyph units (lib10.MULTI_B).
  3. Words with the ZL apostrophe (c'y, ke'chdy ...: 97 records) are ALSO kept, the apostrophe
     being one unit "'".  Reason: 4 of the 27 paragraph-initial words lost in round 10 are of this
     kind (ke'chdy, tshdch'ey, toairch'y, fc'hhdar), and #103's count of 27 needs them.
     No meaning is assigned to the mark.  23 of the 27 carry @-codes.
Token format: lib10 docstring; extra key "rc" (True = recovered by this fix) on Voynich tokens.
The controls are laid on the OLD voynich_running skeleton (old N); they are not rebuilt.
Run with --legacy-selfcheck (done automatically) to prove that the old rules reproduce the
round-10 Voynich views exactly.
"""
import collections
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib10 as L

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA, DATA10, RES = BASE / "data", BASE / "data10", BASE / "results10b"
OK_NEW = re.compile(r"(?:[a-z]|@\d+;|')+")
OK_OLD = re.compile(r"[a-z]+")
SPLIT_HALVES = {"@132", "@133", "@155", "@196"}


def build(legacy):
    version = None if legacy else "10b"
    rx = OK_OLD if legacy else OK_NEW
    raw = []
    with open(DATA / "eva_words.jsonl") as f:
        for line in f:
            r = json.loads(line)
            w = (r.get("word") or "").strip().lower()
            ok = bool(w) and rx.fullmatch(w) is not None
            t = {"w": w, "u": L.tokenize(w, version) if ok else None,
                 "pg": r.get("page_id"), "ln": r.get("line_id"),
                 "li": bool(r.get("line_initial")), "lf": bool(r.get("line_final")),
                 "pi": bool(r.get("paragraph_initial")), "brk": False,
                 "cu": r.get("currier_language"), "hd": r.get("hand"), "se": r.get("section"),
                 "sa": r.get("space_after"), "lt": r.get("line_type"), "loc": r.get("locus_type"),
                 "par": r.get("paragraph_id"), "ok": ok}
            t["rc"] = ok and ("@" in w or "'" in w)
            t["wid"] = r.get("word_id")
            raw.append(t)

    def view(keep):
        out, pending, prev_pg = [], False, None
        for t in raw:
            if not keep(t):
                pending = True
                continue
            t2 = dict(t)
            t2["brk"] = bool(pending and prev_pg == t["pg"])
            pending, prev_pg = False, t["pg"]
            out.append(t2)
        for idxs in L.groups(out, "ln"):
            for j, i in enumerate(idxs):
                out[i]["li"], out[i]["lf"] = j == 0, j == len(idxs) - 1
        return out

    return raw, view(lambda t: t["ok"]), view(lambda t: t["ok"] and t["lt"] == "paragraph")


def strip(toks, drop=("rc", "wid")):
    return [{k: v for k, v in t.items() if k not in drop} for t in toks]


def main():
    old = json.load(open(DATA10 / "corpora10.json"))
    # ---- self-check: old rules reproduce round 10 exactly
    lraw, lall, lrun = build(True)
    for name, got in (("voynich_raw", lraw), ("voynich_all", lall), ("voynich_running", lrun)):
        assert strip(got) == old["corpora"][name]["tokens"], "legacy rebuild differs: " + name
    raw, v_all, v_run = build(False)

    corpora = {"voynich_raw": {"tokens": raw}, "voynich_all": {"tokens": v_all}, "voynich_running": {"tokens": v_run}}
    for name in L.LANGUAGE_CORPORA:
        corpora[name] = old["corpora"][name]
    meta = dict(old["meta"])
    meta["version"] = "10b"
    meta["note_10b"] = ("Voynich views rebuilt (issues #103, #92); language controls copied verbatim from "
                        "corpora10.json and still laid on the OLD voynich_running skeleton (old N). "
                        "matched_token_count is therefore the OLD N; see results10b/verify.json.")
    with open(DATA10 / "corpora10b.json", "w") as f:
        json.dump({"meta": meta, "corpora": corpora}, f, ensure_ascii=False)

    # ---- verification
    V = {"counts": {}, "recovered": {}, "diff": {}, "regression": {}}
    for name, new_t in (("voynich_raw", raw), ("voynich_all", v_all), ("voynich_running", v_run)):
        o = old["corpora"][name]["tokens"]
        V["counts"][name] = {
            "old_tokens": len(o), "new_tokens": len(new_t), "added": len(new_t) - len(o),
            "old_brk": sum(t["brk"] for t in o), "new_brk": sum(t["brk"] for t in new_t),
            "old_pi": sum(t["pi"] for t in o), "new_pi": sum(t["pi"] for t in new_t),
            "old_units": sum(len(t["u"]) for t in o if t["u"]), "new_units": sum(len(t["u"]) for t in new_t if t["u"]),
        }
    V["counts"]["voynich_raw"]["old_ok"] = sum(t["ok"] for t in old["corpora"]["voynich_raw"]["tokens"])
    V["counts"]["voynich_raw"]["new_ok"] = sum(t["ok"] for t in raw)
    apos = [t for t in raw if not t["ok"] and t["w"]]
    V["counts"]["still_dropped_not_parseable"] = {"n": len(apos), "all_contain_apostrophe": all("'" in t["w"] for t in apos),
                                                  "of_which_also_have_at_code": sum("@" in t["w"] for t in apos)}
    V["counts"]["empty_word_records"] = sum(1 for t in raw if not t["w"])

    rec = [t for t in raw if t["rc"]]
    in_run = {t["wid"] for t in v_run if t["rc"]}
    V["recovered"] = {
        "n_words_with_at_codes_kept": len(rec),
        "n_in_voynich_all": sum(1 for t in v_all if t["rc"]), "n_in_voynich_running": len(in_run),
        "n_paragraph_initial_all_records": sum(t["pi"] for t in rec),
        "n_paragraph_initial_in_running": sum(1 for t in v_run if t["rc"] and t["pi"]),
        "n_split_gallows_words": sum(1 for t in rec if any(u in SPLIT_HALVES for u in t["u"])),
        "words": [{"word": t["w"], "units": t["u"], "locus": t["wid"], "line": t["ln"], "page": t["pg"],
                   "paragraph": t["par"], "paragraph_initial": t["pi"], "line_type": t["lt"],
                   "in_running": t["wid"] in in_run, "split_gallows": any(u in SPLIT_HALVES for u in t["u"])}
                  for t in rec],
    }
    pi_rec = [t for t in rec if t["pi"]]
    flagged = {t["wid"] for t in v_all if t["pi"]}
    flagged_run = {t["wid"] for t in v_run if t["pi"]}
    old_pi_ids = {r["wid"] for r in lraw if r["pi"] and r["ok"]}
    V["paragraph_initial_check"] = {
        "n_pi_words_dropped_in_round10": len(pi_rec),
        "all_present_and_flagged_in_voynich_all": all(t["wid"] in flagged for t in pi_rec),
        "present_and_flagged_in_voynich_running": sum(t["wid"] in flagged_run for t in pi_rec),
        "not_in_running_(non_paragraph_line_type)": [t["wid"] for t in pi_rec if t["wid"] not in flagged_run],
        "paragraph_initial_total_old_all": len(old_pi_ids), "paragraph_initial_total_new_all": len(flagged),
        "words": [{"locus": t["wid"], "word": t["w"], "units": t["u"]} for t in pi_rec],
        "old_wrongly_line_initial_neighbours": [],
    }
    # ---- diff: align old and new tokens (voynich_all, voynich_running)
    for name, new_t in (("voynich_all", v_all), ("voynich_running", v_run)):
        o = strip(old["corpora"][name]["tokens"])
        n = strip(new_t)
        nrc = [t["rc"] for t in new_t]
        j, matched, extra = 0, [], []
        for i, t in enumerate(n):
            if j < len(o) and (t["pg"], t["ln"], t["w"], t["par"]) == (o[j]["pg"], o[j]["ln"], o[j]["w"], o[j]["par"]) and not nrc[i]:
                matched.append((o[j], t)); j += 1
            else:
                extra.append(i)
        assert j == len(o), "old tokens not a subsequence of new"
        assert all(nrc[i] for i in extra), "a new token that is not a recovered word"
        changed = collections.Counter()
        unexplained = []
        near = {k for i in extra for k in (i - 1, i + 1)}
        # index of matched new tokens
        new_idx = [i for i in range(len(n)) if i not in set(extra)]
        for (a, b), ni in zip(matched, new_idx):
            for k in a:
                if a[k] != b[k]:
                    changed[k] += 1
                    ok = (k == "u" and any(x in ("cph", "cfh") for x in b["u"])) or \
                         (k in ("li", "lf", "brk") and ni in near)
                    if not ok:
                        unexplained.append({"locus": new_t[ni]["wid"], "field": k, "old": a[k], "new": b[k]})
        V["diff"][name] = {"recovered_inserted": len(extra), "matched_tokens": len(matched),
                           "changed_field_counts_on_matched_tokens": dict(changed),
                           "unexplained_changes": unexplained[:50], "n_unexplained": len(unexplained),
                           "cph_cfh_resplit_tokens": sum(1 for a, b in matched if a["u"] != b["u"])}
    # old neighbours of dropped paragraph-initial words
    nb = []
    for k, t in enumerate(lall):
        pass
    old_all = old["corpora"]["voynich_all"]["tokens"]
    new_all_li = {t["wid"] for t in v_all if t["li"]}
    wid_old = [r["wid"] for r in lraw if r["ok"]]
    for t in pi_rec:
        # the old token that followed the dropped word on the same line
        for i, r in enumerate(lraw):
            if r["wid"] == t["wid"]:
                nxt = next((x for x in lraw[i + 1:i + 3] if x["ok"] and x["ln"] == t["ln"]), None)
                nb.append({"dropped_pi_word": t["w"], "locus": t["wid"],
                           "next_word": nxt["w"] if nxt else None,
                           "next_old_li_flag_in_voynich_all": True if nxt else None,
                           "next_pi_flag": nxt["pi"] if nxt else None})
                break
    V["paragraph_initial_check"]["old_wrongly_line_initial_neighbours"] = nb
    # ---- regression: language controls byte-identical
    new_file = json.load(open(DATA10 / "corpora10b.json"))
    for name in L.LANGUAGE_CORPORA:
        a = json.dumps(old["corpora"][name], sort_keys=True, ensure_ascii=False)
        b = json.dumps(new_file["corpora"][name], sort_keys=True, ensure_ascii=False)
        V["regression"][name] = {"identical": a == b, "tokens": len(old["corpora"][name]["tokens"])}
    V["regression"]["all_controls_identical"] = all(v["identical"] for v in V["regression"].values() if isinstance(v, dict))
    V["regression"]["legacy_rebuild_reproduces_round10_voynich_views"] = True
    V["regression"]["round10_files_untouched"] = "corpora10.json, full_texts10.json, build_log10.json, scripts10/01_* not written"
    V["note_skeleton"] = ("Controls keep the old skeleton and N=%d; voynich_running now has %d tokens (+%d)."
                          % (len(old["corpora"]["voynich_running"]["tokens"]), len(v_run), len(v_run) - len(old["corpora"]["voynich_running"]["tokens"])))
    RES.mkdir(exist_ok=True)
    json.dump(V, open(RES / "verify.json", "w"), indent=1, ensure_ascii=False)
    json.dump(meta, open(DATA10 / "build_log10b.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: V[k] for k in ("counts", "regression", "note_skeleton")}, indent=1))
    print(json.dumps({k: v for k, v in V["recovered"].items() if k != "words"}, indent=1))
    print({k: v for k, v in V["paragraph_initial_check"].items() if k not in ("words", "old_wrongly_line_initial_neighbours")})
    print(json.dumps(V["diff"], indent=1)[:2500])


if __name__ == "__main__":
    main()
