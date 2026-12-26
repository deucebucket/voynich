#!/usr/bin/env python3
"""Round 14, test 5: apply the test-5 criteria.  Writes results14/verdicts5.json and
results14/tables5.md."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from positional import report as R  # noqa: E402
from positional.common import CONTROLS, RESULTS, save  # noqa: E402
from positional.criteria5 import BODIES, FEATURES, Z5  # noqa: E402

STATS = [f"{f}|{b}" for b in BODIES for f in FEATURES]


def zz(res, null, k):
    v = res.get(null, {}).get(k)
    return None if v is None else v["z"]


def k1(res):
    hits = [k for k in STATS if (zz(res, "stratified", k) or 0) > Z5 and (zz(res, "same_page", k) or 0) > Z5]
    return {"pass": bool(hits), "passing": hits,
            "max_z_stratified": max((zz(res, "stratified", k) or -99) for k in STATS),
            "max_z_same_page": max((zz(res, "same_page", k) or -99) for k in STATS),
            "max_abs_z_both": max(abs(zz(res, n, k) or 0) for k in STATS for n in ("stratified", "same_page")),
            "max_z_unstratified": max((zz(res, "unstratified", k) or -99) for k in STATS)}


def row(label, res):
    return [label, res["n_paragraphs"], res["n_same_word_pairs"]] + [
        "/".join(R.fz(zz(res, n, k)) for n in ("stratified", "same_page", "unstratified") if n in res) for k in STATS]


def win_rows(label, wins, keys):
    return [[label, w, d["n_paragraphs"]] + [R.fz(zz(d, "stratified", k)) for k in keys] for w, d in wins.items()]


def k2(wins, key):
    z = {w: zz(d, "stratified", key) for w, d in wins.items()}
    early = (z.get("words_1_5") or 0) > Z5
    late = all((z.get(w) or 0) < 2 for w in ("words_21_40", "words_41_end"))
    return {"z": z, "decaying": early and late}


def main():
    d = R.load("key_indicator.json")
    md, ver = [], {"controls": {}, "confound": {}, "voynich": {}}
    head = ["text", "paragraphs", "same-word pairs"] + STATS
    md.append("## T5a. Whole body: z under stratified / same_page / unstratified nulls\n")
    rows = []
    for name in CONTROLS:
        ver["controls"][name] = {}
        for lab, x in d["controls"][name].items():
            rows.append(row(f"{name} {lab}", x["whole_body"]))
            ver["controls"][name][lab] = dict(k1(x["whole_body"]), reuse_share=x["reuse_share"])
    for lab, x in d["confound"].items():
        rows.append(row(f"confound {lab}", x["whole_body"]))
        w = x["whole_body"]
        ver["confound"][lab] = {
            "unstratified_max_z": max((zz(w, "unstratified", k) or -99) for k in STATS),
            "stratified_max_abs_z": max(abs(zz(w, "stratified", k) or 0) for k in STATS),
            "same_page_max_abs_z": max(abs(zz(w, "same_page", k) or 0) for k in STATS)}
    for lab, x in d["voynich"].items():
        rows.append(row(f"voynich {lab}", x["whole_body"]))
        ver["voynich"][lab] = dict(k1(x["whole_body"]), reuse_share=x["reuse_share"],
                                   z={k: {n: zz(x["whole_body"], n, k) for n in ("stratified", "same_page", "unstratified")} for k in STATS})
    md.append(R.md_table(head, rows) + "\n")

    md.append("## T5b. Windows: stratified z\n")
    keys = STATS
    rows = []
    for name in CONTROLS:
        for lab, x in d["controls"][name].items():
            if "windows" in x:
                rows += win_rows(f"{name} {lab}", x["windows"], keys)
                ver["controls"][name][lab]["K2"] = {k: k2(x["windows"], k) for k in keys}
    vw = d["voynich"]["running"]["windows"]
    rows += win_rows("voynich running", vw, keys)
    ver["voynich"]["running"]["K2"] = {k: k2(vw, k) for k in keys}
    ver["voynich"]["running"]["windows_same_page_z"] = {w: {k: zz(x, "same_page", k) for k in keys} for w, x in vw.items()}
    md.append(R.md_table(["text", "window", "paragraphs"] + keys, rows) + "\n")

    md.append("## T5c. Cross-paragraph reuse of word types (K3)\n")
    rows = [[f"{n} {lab}", f"{x['reuse_share']:.3f}"] for n in CONTROLS for lab, x in d["controls"][n].items()]
    rows += [[f"voynich {lab}", f"{x['reuse_share']:.3f}"] for lab, x in d["voynich"].items()]
    md.append(R.md_table(["text", "share of body tokens whose type recurs in another paragraph"], rows) + "\n")

    pk = {"mono_detected": {n: ver["controls"][n]["mono"]["pass"] for n in CONTROLS},
          "vigenere_detected": {n: ver["controls"][n]["vigenere"]["pass"] for n in CONTROLS},
          "decay_detected": {n: any(v["decaying"] for v in ver["controls"][n]["vigenere_span10"]["K2"].values()) for n in CONTROLS},
          "no_key_clean": {n: all(ver["controls"][n][lab]["max_abs_z_both"] < Z5
                                  for lab in ("plain", "titles_keywords_no_key", "titles_unique_no_key")) for n in CONTROLS},
          "confound": {lab: v["unstratified_max_z"] > Z5 and v["stratified_max_abs_z"] < Z5 for lab, v in ver["confound"].items()}}
    ver["PK"] = pk
    plain = [ver["controls"][n]["plain"]["reuse_share"] for n in CONTROLS]
    ver["K3"] = {"voynich": ver["voynich"]["running"]["reuse_share"], "plain_range": [min(plain), max(plain)],
                 "keyed_drop": {n: {c: ver["controls"][n]["plain"]["reuse_share"] - ver["controls"][n][c]["reuse_share"]
                                    for c in ("mono", "vigenere")} for n in CONTROLS}}
    ver["K3"]["inconsistent_with_rekeying"] = (
        ver["K3"]["voynich"] >= min(plain) - 0.10
        and all(v >= 0.30 for d_ in ver["K3"]["keyed_drop"].values() for v in d_.values()))
    save("verdicts5.json", ver)
    (RESULTS / "tables5.md").write_text("# Round 14, test 5 tables (generated by scripts14/147_summarize_key.py)\n\n" + "\n".join(md))
    print("wrote verdicts5.json, tables5.md")


if __name__ == "__main__":
    main()
