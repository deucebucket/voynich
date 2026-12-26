#!/usr/bin/env python3
"""The model's word breaks where ZL has none (held-out lines), as a contact sheet for review.

Alignment model -> ZL (common46.levenshtein_ops); an inserted ' ' is an extra break.  For each one
the RF1b (folded) reading is checked for a break at the same ZL position.  Sheet:
results46/extra_spaces.png (red line = model break), list: results46/extra_spaces46.json.
"""
import json
import re
from PIL import Image, ImageDraw, ImageFont
import common46 as C

TILE_H, TILE_W, CAP, COLS = 110, 520, 34, 2


def back(s):
    for k, v in sorted(C.MULTI.items(), key=lambda kv: -len(kv[0])):
        s = s.replace(k, v)
    return re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m.group(1))), s)


def breaks_before(hyp, ref):
    """ZL indices before which hyp inserts a space"""
    _, ops = C.levenshtein_ops(hyp, ref)
    out, nxt = [], 0
    for op, a, b, ai, bi in ops:
        if op == "I":
            if a == " ":
                out.append((ai, nxt))
        else:
            nxt = bi + 1
    return out


def main():
    L = {l["id"]: l for l in json.loads((C.RESULTS / "lines46.json").read_text())["lines"]}
    T = json.loads((C.RESULTS / "heldout_transcription.json").read_text())["lines"]
    shifted = set(json.loads((C.RESULTS / "line_shift46.json").read_text())["flagged"])
    rows = []
    for t in T:
        l = L[t["line"]]
        h = back(t["model"])
        units = t["units"]
        if len(units) != len(h):
            continue
        rf = C.fold_rf(l["rf"]) if l["rf"] else ""
        rf_br = {nx for _, nx in breaks_before(rf, l["zl"])}
        for ai, nx in breaks_before(h, l["zl"]):
            z = l["zl"]
            adj = (nx < len(z) and z[nx] == " ") or (nx > 0 and z[nx - 1] == " ") or nx == 0 or nx >= len(z)
            rows.append(dict(adjacent_to_zl_break_or_line_end=adj, line=t["line"], name=l["name"], page=t["page"], conf=units[ai]["conf"], x=sum(units[ai]["x"]) / 2,
                             zl_context=C.readable(z[max(0, nx - 8):nx]) + " | " + C.readable(z[nx:nx + 8]),
                             rf1b_has_break=nx in rf_br, page_line_mapping_shifted=t["page"] in shifted,
                             p=l["box"]["p"], cy=l["box"]["cy"] - l["box"]["r0"]))
    rows.sort(key=lambda r: (r["page_line_mapping_shifted"], -r["conf"]))
    allrows = rows
    rows = [r for r in allrows if not r["adjacent_to_zl_break_or_line_end"]]     # a doubled break next to a ZL break is not a new break
    C.dump(C.RESULTS / "extra_spaces46.json", dict(n_inserted_spaces=len(allrows),
                                                   n_adjacent_to_zl_break_or_line_end=len(allrows) - len(rows),
                                                   n=len(rows), n_rf1b_agrees=sum(r["rf1b_has_break"] for r in rows),
                                                   n_on_shifted_pages=sum(r["page_line_mapping_shifted"] for r in rows),
                                                   rows=rows, adjacent=[r for r in allrows if r["adjacent_to_zl_break_or_line_end"]]))
    try:
        font = ImageFont.load_default(size=15)
    except TypeError:
        font = ImageFont.load_default()
    nrow = (len(rows) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * (TILE_W + 10) + 10, nrow * (TILE_H + CAP + 10) + 50), "white")
    dr = ImageDraw.Draw(sheet)
    dr.text((10, 6), f"Round 46: the {len(rows)} word breaks the recognizer puts inside a ZL word (held-out pages). Red line = model break.", fill="black", font=font)
    dr.text((10, 22), "Caption: ZL text either side of the break; RF1b = whether RF1b also breaks there; conf = model confidence.", fill="black", font=font)
    for k, r in enumerate(rows):
        im = Image.open(C.VAR / "lines" / f"{r['name']}.png").convert("RGB")
        p = r["p"]
        a, b = max(0, int(r["x"] - 2.5 * p)), min(im.width, int(r["x"] + 2.5 * p))
        crop = im.crop((a, 0, b, im.height))
        ImageDraw.Draw(crop).line((r["x"] - a, max(0, r["cy"] - 0.6 * p), r["x"] - a, min(im.height - 1, r["cy"] + 0.6 * p)),
                                  fill=(220, 0, 0), width=3)
        s = min(TILE_H / crop.height, TILE_W / crop.width)
        crop = crop.resize((max(1, int(crop.width * s)), max(1, int(crop.height * s))))
        rr, cc = divmod(k, COLS)
        x, y = 10 + cc * (TILE_W + 10), 40 + rr * (TILE_H + CAP + 10)
        sheet.paste(crop, (x, y))
        dr.text((x, y + TILE_H + 2), f"#{k + 1} {r['line']}  ZL '{r['zl_context']}'", fill="black", font=font)
        dr.text((x, y + TILE_H + 18), f"RF1b break: {'yes' if r['rf1b_has_break'] else 'no'}   conf {r['conf']:.2f}"
                + ("   (page line mapping shifted)" if r["page_line_mapping_shifted"] else ""), fill=(150, 0, 0), font=font)
    sheet.save(C.RESULTS / "extra_spaces.png", optimize=True)
    print(len(allrows), "inserted;", len(rows), "inside a ZL word; rf1b agrees", sum(r["rf1b_has_break"] for r in rows), "shifted", sum(r["page_line_mapping_shifted"] for r in rows))


if __name__ == "__main__":
    main()
