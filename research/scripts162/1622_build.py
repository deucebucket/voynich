#!/usr/bin/env python3
"""Round 162: build the real line-preserving control corpora (no metric is computed here).

Inputs   data162/raw/menota/texts/*.xml (1620_fetch_menota.py), data162/raw/aberdeen/ (1621_fetch_aberdeen.py)
Outputs  data162/corpora162.json   (git-ignored; records, see common162 docstring)
         results162/build_log162.json (committed; counts and data provenance only)

Selection rules (prereg section 2):
  medieval      = Menota header origDate upper year <= 1450 and CC BY-SA 4.0 stated in the header
  RV  run-on verse   = stanza (<lg>) tokens on their manuscript lines, medieval texts with >= 1 stanza
  LV  lineated verse = the same stanzas laid out one <l> verse line per line (whole words)
  PR  prose          = verse-free manuscript lines of the same manuscripts as RV
  PRA prose (Arm 2)  = verse-free manuscript lines of every medieval Menota text
  ABD Latin prose    = Aberdeen Bestiary (MS 24) lines
"""
import collections, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common162 as C  # noqa: E402


def main():
    texts = sorted((C.RAW / "menota" / "texts").glob("*.xml"))
    log = {"texts": {}, "sets": {}}
    RV, PR, LV, PRA = [], [], [], []
    for p in texts:
        toks, info = C.menota_text(p)
        src = p.stem
        med = info["year_max"] is not None and info["year_max"] <= C.MEDIEVAL_MAX_YEAR and info["cc_by_sa_4"]
        rv, pr, lv = C.menota_records(src, toks)
        e = {"year_min": info["year_min"], "year_max": info["year_max"], "cc_by_sa_4": info["cc_by_sa_4"],
             "medieval": med, "unknown_entities": info["unknown_entities"], "counts": info["counts"],
             "n_tokens": len(toks), "n_empty_tokens": sum(1 for t in toks if not t["txt"]),
             "rv_records": len(rv), "pr_records": len(pr), "lv_records": len(lv),
             "rv_breaks": sum(r["adj"] for r in rv), "pr_breaks": sum(r["adj"] for r in pr),
             "pr_par_starts_at_line": sum(bool(r.get("par_start_here")) for r in pr),
             "h_gaps_in_prose": sum(len(r["gap"]) for r in pr)}
        log["texts"][src] = e
        if not med:
            continue
        PRA += pr
        if rv:
            RV += rv
            LV += lv
            PR += pr
    ABD = C.aberdeen_records()

    def split_rate(recs):
        n = s = 0
        for i, r in enumerate(recs):
            if r["adj"] and i > 0 and recs[i - 1]["words"]:
                n += 1
                s += recs[i - 1]["wid"][-1] == r["wid"][0]
        return {"breaks": n, "word_split_breaks": s, "rate": s / n if n else None}
    for name, recs in (("RV", RV), ("PR", PR), ("LV", LV), ("PRA", PRA), ("ABD", ABD)):
        log["sets"][name] = {"records": len(recs), "tokens": sum(len(r["words"]) for r in recs),
                             "sources": sorted({r["src"] for r in recs}), "split": split_rate(recs),
                             "h_gaps": sum(len(r["gap"]) for r in recs)}
    log["sets"]["PRA"]["par_starts_at_line"] = sum(bool(r.get("par_start_here")) for r in PRA)
    json.dump({"RV": RV, "PR": PR, "LV": LV, "PRA": PRA, "ABD": ABD}, open(C.DATA / "corpora162.json", "w"))
    C.jdump(log, C.RES / "build_log162.json")
    for k, v in log["sets"].items():
        print(k, {kk: vv for kk, vv in v.items() if kk != "sources"}, len(v["sources"]), "sources")


if __name__ == "__main__":
    main()
