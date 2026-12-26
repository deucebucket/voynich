#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 115 step 8: pull Owner's confirmed labels ("Which symbol is this?" answers, atlas-labels) and the
"doesn't belong" flags (atlas-flags) from the workshop, into data115/confirmed_labels.json and
data115/atlas_flags.json.  The next 1152_ink.py run applies confirmed labels (confirmed > machine).

    python3 scripts115/1157_feedback.py [--url http://127.0.0.1:8461] [--token-file var/workshop-sync.token]
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import get_path, get  # noqa: E402  (portability: no hard-coded paths)
import argparse
import json
import sys
import urllib.request

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib115 as L  # noqa: E402


def get(url, token):
    req = urllib.request.Request(url)
    req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=get("workshop_url"))
    ap.add_argument("--token-file", default=str(get_path("workshop_token_file") or L.DATA_ROOT / "var" / "workshop-sync.token"))
    a = ap.parse_args()
    tok = open(a.token_file).read().strip()
    base = a.url.rstrip("/") + "/api/manuscripts/voynich"
    labels, flags = {}, []
    for rec in get(base + "/atlas-labels", tok):
        d = rec.get("data") or {}
        t = d.get("t")
        if t in (None, "unclear"):
            continue
        labels[rec["key"]] = dict(t=t, author=rec.get("author"), ts_ms=rec.get("ts_ms"), task=d.get("task"))
    for rec in get(base + "/atlas-flags", tok):
        d = rec.get("data") or {}
        if d.get("flagged"):
            flags.append(dict(key=rec["key"], note=d.get("note"), author=rec.get("author"), ts_ms=rec.get("ts_ms")))
    L.dump(L.DATA / "confirmed_labels.json", dict(note="answers to 'Which symbol is this?' (type keys; 'not-a-glyph' = not a glyph)",
                                                 labels=labels), indent=1)
    L.dump(L.DATA / "atlas_flags.json", dict(note="'doesn't belong' flags on type assignments", flags=flags), indent=1)
    print(f"{len(labels)} confirmed labels, {len(flags)} flags")


if __name__ == "__main__":
    main()
