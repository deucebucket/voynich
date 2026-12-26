"""Re-cut Trace-it task crops from the ink each task's line owns (v2 traces), so tall and low-hanging letters are
not cut off by a nominal line height.

python3 -m tools.stroketrace.v2.recut_tasks --tasks data96v2/trace_tasks.json --traces DIR --out data96v2/trace_tasks.v2.json

Per task (original box B, 240 x 90 page px):
1. The task's line = the text line with the most traced stroke length inside B (v2 page file, line ids after the
   OCR-verified line map).
2. Owned strokes = strokes of that line with >= 50 % of their points inside B's x-range and some point within B's
   y-range +- one line pitch, taken whole; strokes spanning > 2.2 line pitches vertically (drawing strokes, line-to-line
   runs) are excluded and counted. Where the box has no text-classed ink (pages without line geometry, drawings),
   all ink touching the box (+- 0.25 pitch) is owned, under the same cap, with line "unassigned".
3. New box = union of B and the bounds of the owned strokes' ink (centreline +- half the local width) + 12 px padding,
   clipped to the page: it only ever grows, so letters the tracer attributed to another line are not cut either.
4. Check: the share of owned ink (centreline points widened by half their width) inside the new box; must be >= 99 %.
The task carries "owned": {"line", "strokes": [[x, y, w, ...], ...]} so the runner can dim other lines' ink.
"""
import argparse
import json
from pathlib import Path

import numpy as np

PAD = 12


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True); ap.add_argument("--traces", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    T = json.loads(Path(a.tasks).read_text())
    out, report = [], []
    for t in T["tasks"]:
        d = json.loads((Path(a.traces) / "pages" / f"{t['page']}.json").read_text())
        W, H = d["summary"]["width"], d["summary"]["height"]
        bx0, by0, bx1, by1 = t["box"]
        pitch = float(np.median([l["pitch"] for l in d["geometry"]["lines"]])) if d["geometry"]["lines"] else 70.0
        inside = {}
        for s in d["strokes"]:
            if s.get("cls") != "text" or s.get("line") is None:
                continue
            p = np.asarray(s["pts"], float)
            m = (p[:, 0] >= bx0) & (p[:, 0] <= bx1) & (p[:, 1] >= by0) & (p[:, 1] <= by1)
            if m.any():
                inside[s["line"]] = inside.get(s["line"], 0.0) + s["length"] * m.mean()
        line = max(inside, key=inside.get) if inside else None
        owned, long_excluded = [], 0
        for s in d["strokes"]:
            if line is not None and (s.get("line") != line or s.get("cls") != "text"):
                continue
            p = np.asarray(s["pts"], float)
            inx = (p[:, 0] >= bx0) & (p[:, 0] <= bx1)
            near = (p[:, 1] >= by0 - (pitch if line is not None else 0.25 * pitch)) & (p[:, 1] <= by1 + (pitch if line is not None else 0.25 * pitch))
            if inx.mean() >= 0.5 and near.any():
                if np.ptp(p[:, 1]) > 2.2 * pitch:
                    long_excluded += 1                     # drawing stroke or a line-to-line run: not cropped in
                    continue
                owned.append(s)
        if not owned:
            out.append(dict(t)); report.append(dict(id=t["id"], line=None, note="no ink in box; box kept")); continue
        P = np.concatenate([np.asarray(s["pts"], float) for s in owned])
        Wd = np.concatenate([np.asarray(s["w"], float) for s in owned]) / 2
        nx0 = int(max(0, min(bx0, np.floor((P[:, 0] - Wd).min()) - PAD)))
        nx1 = int(min(W, max(bx1, np.ceil((P[:, 0] + Wd).max()) + PAD)))
        ny0 = int(max(0, min(by0, np.floor((P[:, 1] - Wd).min()) - PAD)))      # never smaller than the original box:
        ny1 = int(min(H, max(by1, np.ceil((P[:, 1] + Wd).max()) + PAD)))       # ink the tracer gave another line stays in view
        # owned ink inside the new box: centreline points widened by half their width, dense sampling
        tot = ins = 0
        for s in owned:
            p = np.asarray(s["pts"], float); w = np.asarray(s["w"], float) / 2
            for k in range(len(p) - 1):
                for f in np.linspace(0, 1, 6):
                    x, y = p[k] + f * (p[k + 1] - p[k]); r = w[k] + f * (w[k + 1] - w[k])
                    for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r), (0, 0)):
                        tot += 1; ins += (nx0 <= x + dx <= nx1) and (ny0 <= y + dy <= ny1)
        share = ins / max(tot, 1)
        strokes = [[round(v, 1) for x, y, w in zip(np.asarray(s["pts"])[:, 0], np.asarray(s["pts"])[:, 1], s["w"]) for v in (x, y, w)]
                   for s in owned]
        nt = dict(t, box=[nx0, ny0, nx1, ny1], owned=dict(line=str(line) if line is not None else "unassigned", strokes=strokes))
        out.append(nt)
        report.append(dict(id=t["id"], line=line if line is not None else "unassigned", old=t["box"], new=nt["box"], n_owned=len(owned),
                           long_strokes_excluded=long_excluded, owned_ink_inside=round(share, 4),
                           grew_px=dict(top=by0 - ny0, bottom=ny1 - by1, left=bx0 - nx0, right=nx1 - bx1)))
    res = dict(T, tasks=out, recut=dict(rule=__doc__.strip().split("\n\n")[0], pad_px=PAD, traces="v2 (stroketrace v2.3 book-run pages)"))
    Path(a.out).write_text(json.dumps(res, indent=1))
    Path(a.out).with_suffix(".report.json").write_text(json.dumps(report, indent=1))
    sh = [r["owned_ink_inside"] for r in report if "owned_ink_inside" in r]
    print(len(out), "tasks;", len(sh), "re-cut; min owned-ink inside", min(sh) if sh else None, "; below 0.99:",
          [r["id"] for r in report if r.get("owned_ink_inside", 1) < 0.99], "; no-ink:", [r["id"] for r in report if r.get("line") is None])
    hs = [r["new"][3] - r["new"][1] for r in report if "new" in r]; ws = [r["new"][2] - r["new"][0] for r in report if "new" in r]
    print("height", min(hs), int(np.median(hs)), max(hs), "width", min(ws), int(np.median(ws)), max(ws))


if __name__ == "__main__":
    main()
