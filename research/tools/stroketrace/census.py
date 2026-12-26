"""Book-wide counts from a finished run: interline joins, cross strokes, pen-direction coverage.

python3 -m tools.stroketrace.census RUN_DIR OUT.json [--meta META.jsonl] [--hash PARAMS_HASH]

Interline joins are compact components only (see compact_joins) and are counted only on pages whose line geometry is matched to transcription line ids
(sources 'manifest' / 'boxes'); 'auto' geometry is reported separately and not pooled, because the
automatic detector is unreliable on pages with drawings. A line pair is two consecutive lines (by
band centre) less than 1.6 pitch apart; rate = joins per 100 line pairs.
META (optional): jsonl with page_id, hand, section (e.g. a transcription line file) for breakdowns.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path


def line_pairs(lines):
    ls = sorted(lines, key=lambda l: l["cy"])
    return sum(1 for a, b in zip(ls, ls[1:]) if b["cy"] - a["cy"] < 1.6 * max(a["pitch"], b["pitch"]))


MAX_H, MAX_W, MAX_N = 2.2, 3.0, 30     # compact-join filter (in line pitches / strokes)


def compact_joins(d):
    """Joins whose ink component holds ink of both rows (non-crossing strokes assigned to each of the
    two lines: a tall letter or a descender that only reaches into the other row's band is not a join)
    and is compact: bounding box <= MAX_H pitches tall and <= MAX_W wide,
    <= MAX_N strokes. Excludes meshes traced over painted drawings and stains inside text blocks."""
    lines = {l["id"]: l for l in d["geometry"]["lines"]}
    comps = {}
    for s in d["strokes"]:
        comps.setdefault(s.get("comp"), []).append(s)
    out = []
    for j in d["joins"]:
        sts = comps.get(j["comp"], [])
        if not sts:
            continue
        pts = [p for s in sts for p in s["pts"]]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        pitch = 0.5 * (lines[j["upper"]]["pitch"] + lines[j["lower"]]["pitch"]) if j["upper"] in lines and j["lower"] in lines else 70.0
        # ink of BOTH rows in the component: non-crossing strokes whose own line is each of the two lines
        own = {s.get("line") for s in sts if not s.get("cross") and s.get("cls") == "text"}
        if j["upper"] not in own or j["lower"] not in own:
            continue
        if (max(ys) - min(ys)) <= MAX_H * pitch and (max(xs) - min(xs)) <= MAX_W * pitch and len(sts) <= MAX_N:
            out.append(j)
    return out


def main(argv):
    run, out = Path(argv[0]), Path(argv[1])
    meta = {}
    if "--meta" in argv:
        for line in open(argv[argv.index("--meta") + 1]):
            r = json.loads(line)
            meta.setdefault(r["page_id"], (r.get("hand"), r.get("section")))
    want = argv[argv.index("--hash") + 1] if "--hash" in argv else None
    pages, stale = [], []
    for p in sorted((run / "pages").glob("*.json")):
        d = json.loads(p.read_text())
        if want and d.get("params_hash") != want:
            stale.append(p.stem)          # traced with other code/parameters: not counted
            continue
        s = d["summary"]
        g = d["geometry"]
        cj = compact_joins(d)
        orig = defaultdict(int)
        for j in cj:
            for o in j.get("origin") or []:
                orig["upper" if o == j["upper"] else "lower" if o == j["lower"] else (o or "none")] += 1
        pages.append(dict(page=s["page"], source=g["source"], lines=len(g["lines"]), pairs=line_pairs(g["lines"]),
                          joins=len(cj), joins_all_components=len(d["joins"]), cross=s["n_cross"], strokes=s["n_strokes"], text=s["n_text"],
                          dir_det=s.get("direction_determinable"), origin=dict(orig),
                          hand=meta.get(s["page"], (None, None))[0], section=meta.get(s["page"], (None, None))[1]))
    def agg(rows):
        pairs = sum(r["pairs"] for r in rows)
        joins = sum(r["joins"] for r in rows)
        o = defaultdict(int)
        for r in rows:
            for k, v in r["origin"].items():
                o[k] += v
        return dict(pages=len(rows), line_pairs=pairs, joins=joins,
                    joins_all_components=sum(r["joins_all_components"] for r in rows),
                    joins_per_100_pairs=round(100 * joins / pairs, 1) if pairs else None,
                    cross_strokes=sum(r["cross"] for r in rows), origin_of_crossers=dict(o))
    matched = [r for r in pages if r["source"] in ("manifest", "boxes")]
    auto = [r for r in pages if r["source"] == "auto"]
    by_hand, by_sec = defaultdict(list), defaultdict(list)
    for r in matched:
        by_hand[str(r["hand"])].append(r)
        by_sec[str(r["section"])].append(r)
    res = dict(params_hash=want, n_pages=len(pages), skipped_other_hash=stale, strokes_total=sum(r["strokes"] for r in pages),
               geometry_sources={k: sum(1 for r in pages if r["source"] == k) for k in ("manifest", "boxes", "auto", "none")},
               matched=agg(matched), auto_not_pooled=agg(auto),
               by_hand={k: agg(v) for k, v in sorted(by_hand.items())},
               by_section={k: agg(v) for k, v in sorted(by_sec.items())},
               reference_pages={r["page"]: dict(joins=r["joins"], pairs=r["pairs"], source=r["source"])
                                for r in pages if r["page"] in ("f66r", "f76r", "f54r", "f4r")},
               direction_determinable_mean=round(sum(r["dir_det"] or 0 for r in pages) / max(len(pages), 1), 3),
               pages=pages)
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "pages"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
