#!/usr/bin/env python3
"""Round 116 step 4: adjudication sheets (render) and the final gold set (build) - prereg section 3.

render: var/round116/sheets/adj/<wid>.jpg = the window's gridded copy with
        grey bars:     glyphs both passes agree on (with type)
        orange bars:   numbered disputed items (a glyph only one pass marked, or a type the passes differ on)
        No machine output is shown.
build:  gold = agreed glyphs (L, R = mean of A and B; agreed type) + adjudicated items
        (results116/gold/raw/ADJ*.json: per window {"window", "items": [{"n", "keep": true/false, "L", "R", "type"}]})
        -> results116/gold/gold.json
Usage: 1164_adjudicate.py render | build
"""
import json
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib116 as L  # noqa: E402
import cv2  # noqa: E402

OUTD = L.VAR / "sheets" / "adj"
PX_PER_P = 340


def render():
    wins = {w["wid"]: w for w in json.loads((L.RES / "gold" / "windows.json").read_text())["windows"]}
    agreed = json.loads((L.RES / "gold" / "agreed.json").read_text())
    queue = json.loads((L.RES / "gold" / "adjudicate.json").read_text())
    OUTD.mkdir(parents=True, exist_ok=True)
    todo = []
    for wid in sorted(queue):
        items = queue[wid]["items"]
        if not items:
            continue
        src = L.VAR / "sheets" / "test" / f"{wid}.jpg"
        sheet = cv2.imread(str(src))
        H, Wd = sheet.shape[:2]
        h = (H - 46 * 3 - 50) // 2
        gy = 50 + h + 46 * 2
        grid = sheet[gy - 46:gy + h + 46].copy()
        off = int(round(0.15 * PX_PER_P))
        X = lambda v: off + int(round(v * L.GRID * PX_PER_P))  # noqa: E731
        rows = 3 + len(items)
        band = np.full((60 + 34 * rows, Wd, 3), 255, np.uint8)
        y = 26
        cv2.putText(band, "grey = both labellers agree; orange = disputed items (numbered)", (10, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
        lane = [0, 0]
        for g in agreed[wid]:
            if g["t"] is None:
                continue
            ln = lane[0] % 2
            yy = y + 10 + ln * 30
            cv2.line(band, (X(g["L"]), yy), (X(g["R"]), yy), (150, 150, 150), 6)
            cv2.putText(band, g["t"], (X(g["L"]), yy + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (90, 90, 90), 1,
                        cv2.LINE_AA)
            lane[0] += 1
        y += 70
        for n, it in enumerate(items, 1):
            yy = y + (n - 1) * 34
            cv2.line(band, (X(it["L"]), yy), (X(it["R"]), yy), (0, 120, 255), 6)
            lab = f"#{n}"
            if it["kind"] == "type":
                lab += f"  type: {it['tA']} or {it['tB']}?"
            else:
                lab += f"  {it.get('tA') or it.get('tB')}  (marked by one labeller only)"
            cv2.putText(band, lab, (min(X(it["R"]) + 8, Wd - 360), yy + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                        (0, 80, 200), 1, cv2.LINE_AA)
        top = sheet[:50 + h]
        out = np.concatenate([top, grid, band], 0)
        cv2.imwrite(str(OUTD / f"{wid}.jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 88])
        todo.append(dict(window=wid, items=[dict(n=n, **it) for n, it in enumerate(items, 1)]))
    L.dump(L.RES / "gold" / "adjudicate_items.json", todo, indent=None)
    L.log("1164_adjudicate", f"rendered {len(todo)} adjudication sheets, {sum(len(t['items']) for t in todo)} items")


def build():
    agreed = json.loads((L.RES / "gold" / "agreed.json").read_text())
    items = {t["window"]: {i["n"]: i for i in t["items"]}
             for t in json.loads((L.RES / "gold" / "adjudicate_items.json").read_text())}
    adj = {}
    for f in sorted((L.RES / "gold" / "raw").glob("ADJ*.json")):
        for w in json.loads(f.read_text()):
            adj[w["window"]] = {int(i["n"]): i for i in w["items"]}
    gold, stats = {}, dict(agreed=0, type_resolved=0, kept=0, dropped=0, missing=0)
    for wid, ag in agreed.items():
        out = []
        dec = adj.get(wid, {})
        typed = {}
        for n, it in items.get(wid, {}).items():
            d = dec.get(n)
            if d is None:
                stats["missing"] += 1
                continue
            if it["kind"] == "type":
                typed[(it["L"], it["R"])] = L.fold(str(d.get("type") or "?"))
                stats["type_resolved"] += 1
            elif d.get("keep"):
                out.append(dict(L=float(d.get("L", it["L"])), R=float(d.get("R", it["R"])),
                                t=L.fold(str(d.get("type") or it.get("tA") or it.get("tB") or "?")), src="adjudicated"))
                stats["kept"] += 1
            else:
                stats["dropped"] += 1
        for g in ag:
            t = g["t"] if g["t"] is not None else typed.get((g["L"], g["R"]), "?")
            out.append(dict(L=g["L"], R=g["R"], t=t, src="agreed"))
            stats["agreed"] += 1
        gold[wid] = sorted(out, key=lambda g: (g["L"], g["R"]))
    n = sum(len(v) for v in gold.values())
    L.dump(L.RES / "gold" / "gold.json", dict(note="final gold glyphs per window: L/R in grid units (0.1 p from the "
                                                   "window's xl), type folded; '?' = unknown", n_glyphs=n,
                                              stats=stats, windows=gold), indent=None)
    L.log("1164_adjudicate", f"gold: {n} glyphs; {stats}")


if __name__ == "__main__":
    {"render": render, "build": build}[sys.argv[1]]()
