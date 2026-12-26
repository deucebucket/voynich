#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Stage 9: split gallows as hand-labelled spans.

The ZL transliteration writes a gallows whose two halves stand apart, with ordinary glyphs between
the legs under the bridge, as {c@132;h} ... {c@133;h}.  The enclosed glyphs are therefore known.
For every such line: what is enclosed, where the span ends relative to word gaps and the frequent
endings, how the lib10 corpora encode the token, and (where the line can be found on a simple page
image) whether the stroke detector traces the bridge to the right half.
Writes results17/split_gallows.json."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from gallows17 import config as C, transcript as T, pagegeom as G, measure as M, words as W
from ghost16 import prep as gprep, lines as glines
import lib10 as L

ZL = C.BASE / "ledger" / "sources" / "voynich_nu_transliterations" / "ZL3b-n.txt"
LABELLED = ["f30v.1", "f80r.34", "f86v6.13", "f95v1.1", "f99v.37"]
LEFT, RIGHT = re.compile(r"\{c@132;h?\}"), re.compile(r"\{[ci]@133;h?\}")
W.NOMINAL_W["<L>"] = 1.6
W.NOMINAL_W["<R>"] = 1.6


def units_of(text):
    """Line text -> [[symbols] per word]; the halves become <L> and <R>, other @-codes one '?' symbol."""
    t = re.sub(r"<[^>]*>", "", text)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = LEFT.sub("\x01", t)
    t = RIGHT.sub("\x02", t)
    t = re.sub(r"\{[^}]*\}", "?", t)
    t = re.sub(r"@\d+;", "?", t)
    out = []
    for w in re.split(r"[.,]", t):
        us, buf = [], ""
        for ch in w:
            if ch in "\x01\x02?" or not ch.isalpha():
                us += T.glyphs_first_split(L.tokenize(buf))
                buf = ""
                if ch in "\x01\x02":
                    us.append("<L>" if ch == "\x01" else "<R>")
                elif ch == "?":
                    us.append("?")
            else:
                buf += ch
        us += T.glyphs_first_split(L.tokenize(buf))
        if us:
            out.append(us)
    return out


def text_case(locus, text):
    body = re.sub(r"<[^>]*>", "", text)
    ml, mr = LEFT.search(body), RIGHT.search(body)
    d = dict(locus=locus, reading=body.split(".")[0] if not mr or mr.start() < len(body.split(".")[0]) else ".".join(body.split(".")[:2]),
             has_left=bool(ml), has_right=bool(mr))
    if ml and mr and ml.end() <= mr.start():
        enclosed = body[ml.end():mr.start()]
        rest = re.split(r"[.,<]", body[mr.end():])[0]
        before_right = body[mr.start() - 1] if mr.start() > 0 else ""
        ending = next((e for e in C.ENDINGS if rest == e), None)
        d.update(enclosed=enclosed, enclosed_glyphs=len(T.glyphs_first_split(L.tokenize(re.sub(r"[^a-z]", "", enclosed)))),
                 crosses_word_gap=("." in enclosed) or ("," in enclosed),
                 right_half_starts_a_word=before_right in ".,",
                 after_right_half=rest,
                 after_right_half_is_frequent_ending=ending is not None,
                 after_right_half_ends_with_frequent_ending=any(rest.endswith(e) for e in C.ENDINGS),
                 span_end_class=("word gap (before the right half)" if before_right in ".," else
                                 ("just before a frequent ending" if ending else "inside a word")))
    return d


def detector(locus, text):
    page, num = locus.split(".")
    PT = G.page_table()
    if page not in PT:
        return dict(attempted=False, why="no simple page image (foldout or composite)")
    PL = T.page_lines()[page]
    para = [x for x in PL if x["line_type"] == "paragraph"]
    k = next((i for i, x in enumerate(para) if x["line_id"] == f"{page}:{num}"), None)
    P = gprep.prep_page(page, PT[page])
    det = glines.detect_lines(P)
    if det is None or k is None:
        return dict(attempted=False, why="no rows detected")
    _, spans = glines.line_map(P, det)
    dark, ty, _ = G.build_darkness(page, PT[page], det["theta"], cache=False)   # never disturbs the stage-1 cache
    units = units_of(text)
    slack = abs(det["n"] - len(para))
    best = None
    for row in range(max(0, k - slack), min(det["n"], k + slack + 1)):
        geo = G.line_geometry(det, spans, row, ty)
        if geo is None:
            continue
        crop, g = M.crop_line(dark, geo)
        ink, _ = M.ink_of(crop, g)
        blobs = W.word_blobs(ink, g["cy"], g["p"], g["x0"], g["x1"])
        if not blobs:
            continue
        rec, _ = M.measure(crop, g, units, window=(blobs[0][0] - 0.4 * g["p"], blobs[0][0] + 0.6 * g["p"]))
        key = (rec["tier"] == "count", rec["tier"] is not None, -abs(row - k))
        if best is None or key > best[0]:
            best = (key, row, rec, g)
    if best is None:
        return dict(attempted=False, why="row not found")
    _, row, rec, g = best
    out = dict(attempted=True, row=row, rows_detected=det["n"], paragraph_lines=len(para), mapping_tier=rec["tier"],
               line_located=bool(rec["tier"] is not None), stroke_traced=rec["stroke"] is not None,
               geo={k2: (float(v) if not isinstance(v, bool) else v) for k2, v in g.items()}, page=page,
               theta=float(det["theta"]), ty=float(ty))
    if rec["stroke"] is not None:
        st = rec["stroke"]
        out.update(leg=st["leg"], xr=st["xr"], length_line_heights=(st["xr"] - st["leg"]) / g["p"], n_legs=st["n_legs"], n_bars=st["n_bars"],
                   end_form=st["end_form"], clipped=st["clipped"])
        if rec["tier"] is not None:
            flat = [(wi, u, xa, xb) for wi, (us, bd) in enumerate(zip(units, rec["glyphs"])) for u, (xa, xb) in zip(us, bd)]
            r = next(((xa, xb) for (_, u, xa, xb) in flat if u == "<R>"), None)
            if r:
                out.update(right_half_x=[r[0], r[1]], endpoint_minus_right_half_start_px=st["xr"] - r[0],
                           endpoint_on_right_half=bool(r[0] - C.TOL_PX <= st["xr"] <= r[1] + 0.4 * g["p"]),
                           glyphs_under=[u for (_, u, xa, xb) in flat if st["leg"] < (xa + xb) / 2 <= st["xr"]])
    return out


def main():
    lines = {}
    for row in ZL.read_text(errors="replace").splitlines():
        m = re.match(r"<(f\w+\.\d+),[^>]*>\s+(.*)", row)
        if m and ("@132" in m.group(2) or "@133" in m.group(2)):
            lines[m.group(1)] = m.group(2)
    raw = L.load_corpus("voynich_raw")
    run_ids = {t["ln"] for t in L.load_corpus("voynich_running")}
    run_first = {}
    for t in L.load_corpus("voynich_running"):
        run_first.setdefault(t["ln"], t)
    out = dict(source=str(ZL.relative_to(C.BASE)), n_lines_with_split_codes=len(lines), cases=[])
    for locus, text in lines.items():
        d = text_case(locus, text)
        d["labelled_by_owner"] = locus in LABELLED
        lid = locus.replace(".", ":")
        toks = [t for t in raw if t["ln"] == lid]
        bad = [t["w"] for t in toks if not t["ok"]]
        rf = run_first.get(lid)
        d["corpus"] = dict(voynich_raw_tokens_kept_not_ok=bad,
                           in_voynich_running=False if bad else True,
                           running_line_first_word=rf["w"] if rf else None, running_first_word_flagged_paragraph_initial=bool(rf["pi"]) if rf else None,
                           paragraph_initial_in_raw=bool(toks and toks[0]["pi"]))
        d["line_initial"] = bool(LEFT.match(re.sub(r"<[^>]*>", "", text)) is not None)
        d["detector"] = detector(locus, text) if (d["labelled_by_owner"] or d["line_initial"]) else dict(attempted=False, why="not line-initial")
        out["cases"].append(d)
    full = [c for c in out["cases"] if c.get("enclosed") is not None]
    out["summary"] = dict(
        complete_pairs=len(full), line_initial=sum(c["line_initial"] for c in out["cases"]),
        span_end_classes={k: sum(c["span_end_class"] == k for c in full) for k in sorted(set(c["span_end_class"] for c in full))},
        rest_after_right_half=[c["after_right_half"] for c in full],
        rest_ends_with_frequent_ending=sum(c["after_right_half_ends_with_frequent_ending"] for c in full),
        enclosed=[c["enclosed"] for c in full],
        detector_attempted=sum(c["detector"]["attempted"] for c in out["cases"]),
        detector_line_located=sum(bool(c["detector"].get("line_located")) for c in out["cases"]),
        detector_endpoint_on_right_half=sum(bool(c["detector"].get("endpoint_on_right_half")) for c in out["cases"]),
        dropped_from_voynich_running=sum(not c["corpus"]["in_voynich_running"] for c in out["cases"]))
    dropped_pi = [t["w"] for t in raw if t["pi"] and not t["ok"] and t["lt"] == "paragraph"]
    out["corpus_note"] = dict(
        paragraph_initial_words_dropped_from_voynich_running=len(dropped_pi), examples=dropped_pi[:12],
        effect="voynich_running keeps only pure [a-z] tokens. A word holding an @-code is kept in voynich_raw as one unparsed string "
               "(ok=False, u=None) and removed from voynich_all and voynich_running; the next word then leads the line WITHOUT the "
               "paragraph-initial flag, so these paragraphs are absent from this round's paragraph starts.")
    (C.RESULTS / "split_gallows.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["summary"], indent=1))
    print(json.dumps(out["corpus_note"])[:600])
    for c in out["cases"]:
        print(c["locus"], c.get("reading"), "| enclosed:", c.get("enclosed"), "| end:", c.get("span_end_class"), "| rest:", c.get("after_right_half"),
              "|", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in c["detector"].items() if k not in ("geo", "theta", "ty")})


if __name__ == "__main__":
    main()
