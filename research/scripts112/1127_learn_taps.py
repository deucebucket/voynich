#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 112: learn from Owner's 'Is this one glyph?' taps (prereg section 6).

Reads the notes export of the local workshop (notes tagged check-reading whose task starts with r112-one-glyph),
keeps the latest answer per (user, item), drops any item of the validation sample or the regression items, and maps
answers to evidence:
  "Yes, one glyph" -> clean          "No" -> not clean (ambiguous)       "It's two" -> merged / split
  "Part of the line above" / "Part of the line below" -> intrusion (from above / below)
With >= MIN_ANSWERS answers it refits, by grid search on the tapped items only, the INTRUSION tau and the MERGED
min_side that maximise agreement between 'clean' by the classifier and 'clean' by the taps, and writes a NEW
versioned params file (results112/params_taps_v<N>.json) plus a log.  The frozen v1 numbers are never overwritten;
a re-run of 1122_classify.py --params <that file> --version taps_v<N> gives the v2 table.
python3 scripts112/1127_learn_taps.py [--url U] [--token-file F]
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import get_path, require  # noqa: E402  (portability: no hard-coded paths)
import collections
import importlib.util
import json
import sys
import time
import urllib.request

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib112 as L  # noqa: E402

MIN_ANSWERS = 40
spec = importlib.util.spec_from_file_location("cl", L.BASE / "scripts112" / "1122_classify.py")
CL = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CL)
EVID = {"Yes, one glyph": "clean", "No": "not_clean", "It's two": "two", "Part of the line above": "intrusion_above",
        "Part of the line below": "intrusion_below", "None / unclear": None}


def fetch(url, token):
    req = urllib.request.Request(url + "/api/manuscripts/voynich/notes/export")
    req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["notes"]


def main():
    a = sys.argv[1:]
    url = a[a.index("--url") + 1] if "--url" in a else require("workshop_url")
    tf = a[a.index("--token-file") + 1] if "--token-file" in a else str(get_path("workshop_token_file") or L.DATA_ROOT / "var" / "workshop-sync.token")
    notes = fetch(url, open(tf).read().strip())
    ex = set()
    f = L.RES / "validation" / "sample.json"
    if f.exists():
        ex |= {i["id"] for i in json.loads(f.read_text())["items"]}
    f = L.RES / "regression.json"
    if f.exists():
        ex |= {i for it in json.loads(f.read_text())["items"] for i in it.get("instance_ids", [])}
    latest = {}
    for n in notes:
        fl = n.get("fields") or {}
        if "check-reading" not in (n.get("tags") or []) or not str(fl.get("task", "")).startswith("r112-one-glyph"):
            continue
        k = (n.get("author"), fl.get("item"))
        if k not in latest or n["created_ms"] >= latest[k]["created_ms"]:
            latest[k] = n
    ans = [(k[1], EVID.get(n["fields"].get("answer"))) for k, n in latest.items()]
    ans = [(i, e) for i, e in ans if e is not None and i not in ex]
    log = dict(time=time.strftime("%Y-%m-%d %H:%M"), n_notes=len(latest), n_usable=len(ans),
               answers=dict(collections.Counter(e for _, e in ans)))
    if len(ans) < MIN_ANSWERS:
        log["refit"] = f"not done: {len(ans)} usable answers < {MIN_ANSWERS}"
        L.dump(L.RES / "taps_log.json", log)
        print(json.dumps(log, indent=1))
        return
    P0 = json.loads(json.dumps(CL.PARAMS))
    for k, v in json.loads((L.RES / "params_tuned.json").read_text()).items():
        P0[k].update(v)
    tapped = dict(ans)

    def score(P):
        _, insts, _, _ = CL.run(P)
        hit = n = 0
        for r in insts:
            e = tapped.get(r["id"].replace(".", ":", 1)) or tapped.get(r["id"])
            if e is None:
                continue
            n += 1
            hit += (not r["labels"]) == (e == "clean")
        return hit / max(n, 1), n
    best = (score(P0)[0], P0)
    for tau in (0.1, 0.15, 0.25, 0.35):
        for ms in (0.03, 0.05, 0.1, 0.15):
            P = json.loads(json.dumps(P0))
            P["INTRUSION"]["tau"] = tau
            P["MERGED"]["min_side"] = ms
            s, n = score(P)
            if s > best[0]:
                best = (s, P)
    v = len(list(L.RES.glob("params_taps_v*.json"))) + 1
    L.dump(L.RES / f"params_taps_v{v}.json", {k: best[1][k] for k in ("INTRUSION", "MERGED")})
    log.update(refit=f"params_taps_v{v}.json", agreement=round(best[0], 4))
    L.dump(L.RES / "taps_log.json", log)
    print(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
