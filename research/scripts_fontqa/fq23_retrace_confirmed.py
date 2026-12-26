#!/usr/bin/env python3
"""Font v6: retrace every provisional glyph that has >= MIN_CONFIRMED owner-confirmed instances.  Rerunnable.

Verdicts come from two places, the later one winning per candidate:
  - results_fontqa/v5/verify_queue/queue.csv, column `verdict` (CONFIRM / REJECT / OTHER), filled by hand;
  - the workshop's votes on the queue records (fq22_publish_queue.py keys v5verify:<glyph>:<rank>; GET
    /api/manuscripts/voynich/font-votes, read-only; thumbs up = CONFIRM, thumbs down = REJECT, note 'other:' = OTHER),
    only with --votes (needs the workshop token; nothing is written to the workshop).
For each glyph with >= MIN_CONFIRMED confirmed instances: the confirmed crops (fq02 cache; illegible look-alikes from
the '?' pool) are registered and their consensus traced exactly as fq11 / fq21 do (v4 restroke, consensus centreline,
missing strokes added); split by page when there are >= 2 x 6, else in-sample (marked).  The best candidate replaces
the glyph's strokes in every family's checkpoint (the rare glyphs share one outline across the families), the glyph is
no longer 'provisional', and the decision is logged.  Then: FQ_ASSEMBLE=1 fq11_v5glyphs.py and fq13_build_v5.py
(with FQ_VERSION=6 and the v6 pens) rebuild the fonts; --rebuild runs both.
-> results_fontqa/v6/retrace_confirmed.json
usage: fq23_retrace_confirmed.py [--votes] [--rebuild]     env FQ_DRY=1 (no checkpoint writes), FQ_QUEUE_DIR
"""
import csv
import json
import os
import pathlib
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402
import fq11_v5glyphs as G5  # noqa: E402
import fq21_composites as C  # noqa: E402

MIN_CONFIRMED = 6
QDIR = pathlib.Path(os.environ.get("FQ_QUEUE_DIR", K.OUT / "v5" / "verify_queue"))
DRY = os.environ.get("FQ_DRY") == "1"          # retrace and log, but write no checkpoint (a test run)


def verdicts(use_votes):
    v = {}
    for r in csv.DictReader(open(QDIR / "queue.csv")):
        if r["verdict"].strip():
            v[(r["glyph"], r["rank"])] = dict(verdict=r["verdict"].strip().upper(), instance=r["instance"], source=r["source"])
    rows = {(r["glyph"], r["rank"]): r for r in csv.DictReader(open(QDIR / "queue.csv"))}
    if use_votes:
        import importlib.util
        spec = importlib.util.spec_from_file_location("vp955", K.BASE / "scripts95" / "955_vote_pack.py")
        vp = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(vp)
        latest = {}
        for rec in vp._req("GET", "/api/manuscripts/voynich/font-votes") or []:
            key = rec.get("key", "")
            if not key.startswith("v5verify:"):
                continue
            if key not in latest or rec.get("ts_ms", 0) > latest[key].get("ts_ms", 0):
                latest[key] = rec
        for key, rec in latest.items():
            _, g, rank = key.split(":", 2)
            d = rec.get("data") or {}
            note = str(d.get("note") or "").strip().lower()
            val = d.get("value", 0)
            verdict = "OTHER" if note.startswith("other") else ("CONFIRM" if val > 0 else ("REJECT" if val < 0 else None))
            if verdict and (g, rank) in rows:
                v[(g, rank)] = dict(verdict=verdict, instance=rows[(g, rank)]["instance"], source=rows[(g, rank)]["source"])
    return v


def confirmed_pool(glyph, ids):
    unit, _ = K.glyph_unit(glyph)
    items = [r for r in K.load_instances(unit) if r["id"] in ids] + [r for r in K.load_instances("?") if r["id"] in ids]
    pool = []
    for r in items:
        ink, raw, cl = K.instance_canvas(r)
        if ink.sum() >= 15:
            pool.append(dict(r=r, ink=ink, raw=raw, cl=cl))
    return pool


def retrace(glyph, pool):
    fam = G5.FAMILIES[0]
    nib = G5.nib_for(fam)
    v3, v4, _ = G5.fonts(fam)
    fr = C.frame_from_pool(glyph, v4, pool)
    if fr is None:
        return None
    cands = {}
    r = G5.restroke(v4[glyph], nib)
    cands["v4"] = r["strokes"]
    _, _, reg_b = G5.score(v4[glyph], fr["build"])
    cs = G5.consensus_strokes(fr["build"], reg_b, nib)
    if cs:
        cands["mc"] = cs["strokes"]
    out = {}
    for tag, st in cands.items():
        mt, _, _, b = C.evaluate(st, nib, fr["test"])
        mb, db, regb, _ = C.evaluate(st, nib, fr["build"])
        out[tag] = dict(strokes=C.pack(st), beauty=b, test=G5.strip(mt))
        add = G5.add_missing(st, db, regb, nib) if mb["missing_segments"] else []
        if add:
            mt2, _, _, b2 = C.evaluate(st + add, nib, fr["test"])
            out[tag + "+miss"] = dict(strokes=C.pack(st + add), beauty=b2, test=G5.strip(mt2))
    pick = C.choose(out, True)
    return dict(pick=pick, candidates=out, split=fr["split"], n_used=fr["n_used"], instances=fr["ids"], lines=fr["lines"])


def main():
    use_votes = "--votes" in sys.argv[1:]
    v = verdicts(use_votes)
    by = {}
    for (g, rank), d in v.items():
        by.setdefault(g, []).append(d)
    log = {}
    for g, ds in sorted(by.items()):
        ids = {d["instance"] for d in ds if d["verdict"] == "CONFIRM" and d["instance"]}
        log[g] = dict(confirmed=len(ids), rejected=sum(d["verdict"] == "REJECT" for d in ds), other=sum(d["verdict"] == "OTHER" for d in ds))
        if len(ids) < MIN_CONFIRMED:
            log[g]["status"] = f"waiting ({len(ids)} of {MIN_CONFIRMED} confirmed)"
            continue
        res = retrace(g, confirmed_pool(g, ids))
        if res is None:
            log[g]["status"] = "confirmed crops could not be registered"
            continue
        for fam in ([] if DRY else G5.FAMILIES):
            ck = G5.ckpt(fam, g)
            if not ck.exists():
                continue
            gj = json.loads(ck.read_text())
            c = res["candidates"][res["pick"]]
            gj["candidates"] = dict(gj.get("candidates", {}), **{"confirmed:" + k: x for k, x in res["candidates"].items()})
            gj.update(pick="confirmed:" + res["pick"], strokes=c["strokes"], beauty=c["beauty"], test=c["test"], eye=False,
                      provisional=False, keep_v4=None, instances=res["instances"], lines=res["lines"], split=res["split"],
                      note=(gj.get("note") or []) + [f"retraced from {len(ids)} owner-confirmed instances (fq23)"])
            gj.pop("keep_v4", None)
            ck.write_text(json.dumps(gj, default=float))
        log[g].update(status="retraced", pick=res["pick"], split=res["split"], test=res["candidates"][res["pick"]]["test"]["grade"])
        print(g, log[g], flush=True)
    K.dump(K.OUT / "v6" / ("retrace_confirmed_dryrun.json" if DRY else "retrace_confirmed.json"), dict(min_confirmed=MIN_CONFIRMED, used_votes=use_votes, glyphs=log))
    if "--rebuild" in sys.argv[1:] and any(x.get("status") == "retraced" for x in log.values()):
        env = dict(os.environ, FQ_ASSEMBLE="1")
        subprocess.run([sys.executable, str(K.BASE / "scripts_fontqa" / "fq11_v5glyphs.py")], env=env, check=True)
        subprocess.run([sys.executable, str(K.BASE / "scripts_fontqa" / "fq13_build_v5.py")], check=True)
    print({g: x.get("status") for g, x in log.items()} or "no verdicts yet")


if __name__ == "__main__":
    main()
