#!/usr/bin/env python3
"""Command line:  python3 tools/glyphs/cli.py run MANIFEST.json OUTDIR
                  python3 tools/glyphs/cli.py run --image page1.png --image page2.png OUTDIR [--k 40] [--name NAME]
                  python3 tools/glyphs/cli.py align OUTDIR/transcription_auto.json REFERENCE.json OUT.json
REFERENCE.json = {"lines": {"<page>|<line>": [[unit, ...] per word]}}
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from glyphs import pipeline, align  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("args", nargs="+", help="[MANIFEST.json] OUTDIR")
    r.add_argument("--image", action="append", default=[])
    r.add_argument("--k", type=int)
    r.add_argument("--name")
    a = sub.add_parser("align")
    a.add_argument("auto")
    a.add_argument("reference")
    a.add_argument("out")
    o = ap.parse_args()
    if o.cmd == "run":
        if o.image:
            man = dict(name=o.name or "Glyph Clusters", pages=[dict(id=pathlib.Path(p).stem, image=p) for p in o.image], params={})
            outdir = o.args[-1]
        else:
            man = json.loads(pathlib.Path(o.args[0]).read_text())
            outdir = o.args[1]
        if o.k:
            man.setdefault("params", {})["k"] = o.k
        if o.name:
            man["name"] = o.name
        pipeline.run(man, outdir)
    else:
        auto = align.auto_lines(json.loads(pathlib.Path(o.auto).read_text()))
        ref = {tuple(k.split("|", 1)): v for k, v in json.loads(pathlib.Path(o.reference).read_text())["lines"].items()}
        res = align.evaluate(auto, ref)
        pathlib.Path(o.out).write_text(json.dumps(res, indent=1))
        print(json.dumps(res["summary"], indent=1))


if __name__ == "__main__":
    main()
