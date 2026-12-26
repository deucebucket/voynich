"""Apply the workshop's human line edits to the text-row <-> ZL line map: line_zl_map.v1 -> v2.

python3 -m tools.stroketrace.v2.apply_line_edits --token-file var/workshop-sync.token \
    [--agent-url http://127.0.0.1:8461] [--map data96v2/line_zl/line_zl_map.v1.json] [--out data96v2/line_zl/line_zl_map.v2.tsv]

Reads GET /api/manuscripts/voynich/line-edits/export (agent token) and writes a TSV with the v1 columns plus
`source` (auto_v1 / human_repair) and `edit_key`, `editor`:
  remove  -> the v1 line is dropped (listed in <out>.removed.tsv)
  relabel -> a v1 line gets a new ZL number, or an unmapped ink row becomes a mapped line (frame geometry of the row)
  add     -> a new line from the drawn centre line (page fractions -> frame coordinates; pitch = drawn height)
The latest edit per line wins. v1 is never modified; an existing output is kept as <out>.bak.
"""
import argparse
import csv
import json
import math
import shutil
import urllib.request
from pathlib import Path

from voyconfig import get  # tools run from the repo root

ROOT = Path(__file__).resolve().parents[3]
COLS = ["zl_line", "page", "line", "status", "cy_frame", "x0", "x1", "pitch", "cer", "cer_prev", "cer_next", "margin", "r17_id", "r17_shift"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--token-file", required=True)
    ap.add_argument("--agent-url", default=get("workshop_url"))
    ap.add_argument("--map", default=str(ROOT / "data96v2/line_zl/line_zl_map.v1.json"))
    ap.add_argument("--sizes", default=None, help="JSON {page: [w, h]} (default: from the agent API)")
    ap.add_argument("--out", default=str(ROOT / "data96v2/line_zl/line_zl_map.v2.tsv"))
    a = ap.parse_args(argv)
    tok = Path(a.token_file).read_text().strip()

    def get(path):
        req = urllib.request.Request(a.agent_url + path, headers={"Authorization": "Bearer " + tok})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())

    v1 = json.loads(Path(a.map).read_text())["pages"]
    edits = sorted(get("/api/manuscripts/voynich/line-edits/export")["edits"], key=lambda e: e["ts_ms"])
    sizes = json.loads(Path(a.sizes).read_text()) if a.sizes else {p["page"]: [p["image"]["width"], p["image"]["height"]] for p in get("/api/manuscripts/voynich/pages") if "image" in p}
    last = {}
    adds = []
    for e in edits:
        if e["action"] == "add":
            adds.append(e)
        else:
            last[(e["page"], e["ref"])] = e
    rows, removed = [], []
    for pg, d in v1.items():
        if d.get("status") != "mapped":
            continue
        for lid, l in d["lines"].items():
            e = last.get((pg, lid))
            r = {"zl_line": lid, "page": pg, "line": l["zl_line"], "status": l["status"], "cy_frame": l["cy"], "x0": l["x0"], "x1": l["x1"], "pitch": l["pitch"],
                 "cer": l["cer"], "cer_prev": l["cer_prev"], "cer_next": l["cer_next"], "margin": l["margin"], "r17_id": l.get("r17_id"), "r17_shift": l.get("r17_shift"),
                 "source": "auto_v1", "edit_key": "", "editor": ""}
            if e and e["action"] == "remove":
                removed.append(dict(r, edit_key=e["key"], editor=e["author"]))
                continue
            if e and e["action"] == "relabel":
                r.update(line=e["zl_line"], zl_line=f"{pg}.{e['zl_line']}", status="human", source="human_repair", edit_key=e["key"], editor=e["author"])
            rows.append(r)
        pitch = sorted(l["pitch"] for l in d["lines"].values())[len(d["lines"]) // 2] if d["lines"] else 70.0
        for u in d.get("rows_unmapped", []):
            e = last.get((pg, f"row:{u['row']}"))
            if e and e["action"] == "relabel":
                rows.append({"zl_line": f"{pg}.{e['zl_line']}", "page": pg, "line": e["zl_line"], "status": "human", "cy_frame": u["cy"], "x0": u["x0"], "x1": u["x1"],
                             "pitch": pitch, "source": "human_repair", "edit_key": e["key"], "editor": e["author"]})
    for e in adds:
        pg = e["page"]
        if pg not in v1 or pg not in sizes:
            continue
        W, H = sizes[pg]
        t, ty = v1[pg]["frame"]["theta"], v1[pg]["frame"]["ty"]
        x0, y0, x1, y1, h = e["line"]
        fr = lambda x, y: (x * W * math.cos(t) + y * H * math.sin(t), -x * W * math.sin(t) + y * H * math.cos(t) + ty)  # noqa: E731
        a0, a1 = fr(x0, y0), fr(x1, y1)
        rows.append({"zl_line": f"{pg}.{e['zl_line']}" if e.get("zl_line") else f"{pg}.add-{e['key']}", "page": pg, "line": e.get("zl_line"), "status": "human",
                     "cy_frame": round((a0[1] + a1[1]) / 2, 1), "x0": round(a0[0], 1), "x1": round(a1[0], 1), "pitch": round(h * H, 1),
                     "source": "human_repair", "edit_key": e["key"], "editor": e["author"]})
    out = Path(a.out)
    if out.exists():
        shutil.copy2(out, out.with_suffix(".tsv.bak"))
    cols = COLS + ["source", "edit_key", "editor"]
    for path, data in ((out, rows), (out.with_suffix(".removed.tsv"), removed)):
        with path.open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", extrasaction="ignore")
            w.writeheader()
            for r in data:
                w.writerow({k: ("None" if r.get(k) is None else r.get(k)) for k in cols})
    print(f"{len(rows)} lines ({sum(r['source'] == 'human_repair' for r in rows)} human), {len(removed)} removed, from {len(edits)} edits -> {out}")


if __name__ == "__main__":
    main()
