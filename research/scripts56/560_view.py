"""Round 56 viewing aid for the by-eye object catalogue.

  python3 scripts56/560_view.py grid  PAGE OUT.png [x0 y0 x1 y1]   # gridded preview (normalised coords)
  python3 scripts56/560_view.py check ENTRIES.json OUT_DIR          # one box-check sheet per page

ENTRIES.json is a JSON list of catalogue entries (each with id, page, bbox, type).
"""
import sys, json, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common56 as C

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "grid":
        page, out = sys.argv[2], sys.argv[3]
        region = [float(v) for v in sys.argv[4:8]] if len(sys.argv) >= 8 else None
        print(C.grid(page, out, region))
    elif cmd == "check":
        entries = json.load(open(sys.argv[2]))
        outdir = pathlib.Path(sys.argv[3]); outdir.mkdir(parents=True, exist_ok=True)
        by = collections.defaultdict(list)
        for e in entries:
            by[e["page"]].append(e)
        for page, es in by.items():
            print(C.check(es, outdir / f"check_{page}.png"))
    else:
        raise SystemExit(__doc__)
