#!/usr/bin/env python3
"""Font v5 step 5: rare glyphs and blank slots -> a ranked human-verification queue.  Nothing is traced here.

Which glyphs: every glyph of the unified family with fewer than MIN_N clean located instances (graded EYE by the
QA, 'provisional' in the v5 build report) and the blank slots (u, z, w, @211-@214).

Candidates per glyph (shape only, no reading):
  (a) transcription positions: every round-112 located instance of the glyph's EVA unit, any hygiene label
      (fq02 crop cache: the rare units carry all their instances);
  (b) look-alikes elsewhere: the round-112 instances transcribed as illegible ('?'), which may hold a rare glyph
      the transcription could not name; each is offered only for the one rare glyph it matches best;
  (c) loci without a box: transcription lines that hold the glyph but have no located instance (page:line from the
      ZL transcription), listed so the glyph can be found by eye on the page.
  Score: normalised correlation of the instance's own ink (CLAHE 2.5 view, registered over scale and shift) with
  the v4 and v3 glyph (the better of the two), the same registration as the QA (fq_common.register).  Ranked by
  source (a before b), then score; (b) candidates enter only with score >= LOOKALIKE_MIN and at most LOOKALIKE_TOP
  per glyph.

-> results_fontqa/v5/verify_queue/
     queue.csv                  one row per candidate: glyph, rank, source, instance id, page, line, page box,
                                round-112 label, template score, crop file, verdict (blank: CONFIRM / REJECT / OTHER)
     crops/<glyph>/<rank>_<id>.jpg   the candidate with context (CLAHE 2.5 above, raw below, box drawn)
     sheets/queue_NN.jpg        contact sheets: the current glyph, then its ranked candidates
     font_candidates_v5.json    the same queue in the workshop vote-pack record format (scripts95/955_vote_pack.py
                                contract: key, svg, family, hand, eva, glyph, version, status, sources[]); written to
                                disk only, never sent to the live workshop
usage: fq15_rare_queue.py
"""
import csv
import json
import pathlib
import re
import sys

import numpy as np
import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402
import fq03_qa as Q  # noqa: E402

FAM = "VoynichWorkshop"
OUT = K.OUT / "v5" / "verify_queue"
BLANK = ["u", "z", "w", "at211", "at212", "at213", "at214"]
LOOKALIKE_MIN = 0.70
LOOKALIKE_TOP = 3
MAX_A = 8


def eye_glyphs():
    qa = json.loads((K.OUT / "qa" / "after" / f"{FAM}.json").read_text())["glyphs"]
    names = [n for n, g in qa.items() if g["grade"] in ("EYE", "EMPTY")]
    for b in BLANK:
        if b not in names:
            names.append(b)
    return names


def svg_of(ttf_glyphset, name):
    from fontTools.pens.svgPathPen import SVGPathPen
    pen = SVGPathPen(ttf_glyphset)
    ttf_glyphset[name].draw(pen)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -1100 1300 1600">'
            f'<path transform="scale(1,-1)" d="{pen.getCommands()}"/></svg>')


def crop_png(r, path):
    """the candidate box with one box-size of context, CLAHE 2.5 above, raw below, at most 320 px wide (JPEG)."""
    x0, y0, x1, y1 = r["box_crop"]
    w, h = x1 - x0, y1 - y0
    X0, Y0 = int(max(0, x0 - w)), int(max(0, y0 - 0.6 * h))
    X1, Y1 = int(min(r["raw"].shape[1], x1 + w)), int(min(r["raw"].shape[0], y1 + 0.6 * h))
    s = min(3.0, 320.0 / max(1, X1 - X0))

    def up(a):
        a = a[Y0:Y1, X0:X1].astype(np.uint8)
        return cv2.cvtColor(cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC), cv2.COLOR_GRAY2BGR)
    a, b = up(r["clahe"]), up(r["raw"])
    for im in (a, b):
        cv2.rectangle(im, (int((x0 - X0) * s), int((y0 - Y0) * s)), (int((x1 - X0) * s), int((y1 - Y0) * s)), (0, 0, 220), 1)
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), np.vstack([a, np.full((4, a.shape[1], 3), 255, np.uint8), b]), [cv2.IMWRITE_JPEG_QUALITY, 85])


def loci_without_box(unit, located_lines):
    """transcription lines holding the unit that have no located instance."""
    pat = re.escape(unit + ";") if unit.startswith("@") else None
    out = []
    for line in open(K.BASE / "data" / "eva_lines.jsonl"):
        r = json.loads(line)
        t = r.get("text", "")
        if pat:
            hit = bool(re.search(pat, t))
        else:
            words = re.split(r"[.,<>\-\s]", re.sub(r"<[^>]*>|\[[^\]]*\]|@\d+;", " ", t))
            hit = any(unit in w for w in words if w)
        if hit and r["line_id"] not in located_lines:
            out.append(dict(line=r["line_id"], text=t[:120]))
    return out


def main():
    from fontTools.ttLib import TTFont
    v4p, _ = K.font_glyphs(K.OUT / "fonts_v4" / FAM / f"{FAM}.ttf")
    v3p, _ = K.font_glyphs(K.BASE / "results95/font_v3/fonts" / FAM / f"{FAM}.ttf")
    v5f = K.OUT / "fonts_v5" / FAM / f"{FAM}.ttf"
    gs = TTFont(str(v5f if v5f.exists() else K.OUT / "fonts_v4" / FAM / f"{FAM}.ttf")).getGlyphSet()
    unk = [dict(r=r, can=K.instance_canvas(r)[0]) for r in K.load_instances("?")]
    # each illegible instance is offered for at most one glyph: the rare glyph whose template it matches best
    names = eye_glyphs()
    T_all = {n: [K.raster(P) for P in (v4p.get(n), v3p.get(n)) if P] for n in names if n not in BLANK}
    unk_best = []
    for u in unk:
        best = max(((n, max(K.register(T, u["can"])[1] for T in Ts)) for n, Ts in T_all.items() if Ts), key=lambda t: t[1],
                   default=(None, 0.0))
        unk_best.append(best)
    rows, records, sheets_rows = [], [], []
    OUT.mkdir(parents=True, exist_ok=True)
    for name in names:
        unit, _ = K.glyph_unit(name)
        if unit is None:
            continue
        temps = [K.raster(P) for P in (v4p.get(name), v3p.get(name)) if P]
        placeholder = name in BLANK
        cands = []
        own = K.load_instances(unit)
        for r in own:
            can = K.instance_canvas(r)[0]
            sc = max((K.register(T, can)[1] for T in temps), default=0.0) if (temps and not placeholder) else 0.0
            cands.append(dict(src="a:transcription", r=r, score=sc))
        cands.sort(key=lambda c: -c["score"])
        cands = cands[:MAX_A]
        if temps and not placeholder:
            look = [dict(src="b:illegible look-alike", r=unk[i]["r"], score=sc) for i, (best, sc) in enumerate(unk_best)
                    if best == name and sc >= LOOKALIKE_MIN]
            look.sort(key=lambda c: -c["score"])
            cands += look[:LOOKALIKE_TOP]
        located = {c["r"]["line"] for c in cands if c["src"].startswith("a")}
        loci = loci_without_box(unit, located) if (len(own) < 2 or placeholder) else []
        tiles = []
        for k, c in enumerate(cands, 1):
            r = c["r"]
            f = OUT / "crops" / K.unit_slug(unit) / f"{k:02d}_{r['id'].replace(':', '_')}.jpg"
            crop_png(r, f)
            rows.append(dict(glyph=name, eva=unit, rank=k, source=c["src"], instance=r["id"], page=r["page"], line=r["line"],
                             hand=r["hand"], box_page=[round(v, 1) for v in r["box"]], label=r["label"],
                             template_score=round(c["score"], 3), crop=K.rel(f), verdict=""))
            tiles.append((f, f"{k}. {r['line']} {r['label'][:5]} {c['score']:.2f} {c['src'][0]}"))
        for k, l in enumerate(loci[:6], len(cands) + 1):
            rows.append(dict(glyph=name, eva=unit, rank=k, source="c:locus without box", instance="", page=l["line"].split(":")[0],
                             line=l["line"], hand="", box_page="", label="", template_score="", crop="", verdict=""))
        key_base = f"v5:{FAM}:{name}"
        records.append(dict(key=key_base, svg=svg_of(gs, name) if name in gs else None, family=FAM, hand=None, eva=unit, glyph=name,
                            version=5, status="needs_verification" if not placeholder else "blank_slot",
                            note=("ranked candidate instances for the owner to confirm (CONFIRM) or reject (REJECT); the glyph is "
                                  "traced only from confirmed instances and stays 'provisional' in the font build report until then"),
                            sources=[dict(folio=r["page"], line=r["line"], unit_index=None, bbox=r["box_page"], bbox_frame=None,
                                          crop_png_url=r["crop"], rank=r["rank"], source=r["source"], label=r["label"],
                                          template_score=r["template_score"])
                                     for r in rows if r["glyph"] == name]))
        sheets_rows.append((name, temps[0] if temps else None, tiles, len(loci)))
        print(name, len(cands), "candidates", len(loci), "loci without box", flush=True)
    with open(OUT / "queue.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            r = dict(r, box_page=json.dumps(r["box_page"]) if r["box_page"] != "" else "")
            w.writerow(r)
    K.dump(OUT / "font_candidates_v5.json", dict(
        contract="scripts95/955_vote_pack.py font_candidate records (key / svg / family / hand / eva / glyph / version / status / "
                 "sources); local file only, not published to the workshop", records=records))
    draw_sheets(sheets_rows)


def draw_sheets(sheets_rows, per=10):
    d = OUT / "sheets"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("*.jpg"):
        old.unlink()
    CELL = 150
    for si in range(0, len(sheets_rows), per):
        bands = []
        for name, T, tiles, nl in sheets_rows[si:si + per]:
            cells = []
            g = np.full((CELL * 2 + 4, CELL, 3), 255, np.uint8)
            if T is not None:
                ys, xs = np.nonzero(T)
                if len(xs):
                    t = T[max(0, ys.min() - 6):ys.max() + 7, max(0, xs.min() - 6):xs.max() + 7]
                    s = min(CELL / t.shape[1], (CELL * 1.5) / t.shape[0], 2.0)
                    t = cv2.resize(t.astype(np.uint8) * 255, (max(1, int(t.shape[1] * s)), max(1, int(t.shape[0] * s))),
                                   interpolation=cv2.INTER_AREA) > 127
                    sub = g[44:44 + t.shape[0], :t.shape[1]]
                    sub[t] = (0, 0, 0)
            cv2.putText(g, name, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
            cv2.putText(g, f"{len(tiles)} cand, {nl} loci", (4, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (90, 90, 90), 1, cv2.LINE_AA)
            cells.append(g)
            for f, lab in tiles[:11]:
                im = cv2.imread(str(f))
                s = min((CELL * 2) / im.shape[0], CELL / im.shape[1])
                im = cv2.resize(im, (max(1, int(im.shape[1] * s)), max(1, int(im.shape[0] * s))), interpolation=cv2.INTER_AREA)
                c = np.full((CELL * 2 + 4, CELL, 3), 255, np.uint8)
                c[:im.shape[0], :im.shape[1]] = im
                cv2.putText(c, lab[:26], (2, CELL * 2), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 0, 160), 1, cv2.LINE_AA)
                cells.append(c)
            band = np.hstack(cells)
            bands.append(band)
        W = max(b.shape[1] for b in bands)
        sheet = np.vstack([np.pad(b, ((0, 8), (0, W - b.shape[1]), (0, 0)), constant_values=230) for b in bands])
        cv2.imwrite(str(d / f"queue_{si // per + 1:02d}.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])


if __name__ == "__main__":
    main()
