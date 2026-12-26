#!/usr/bin/env python3
"""Font v6 step 5: the rare-glyph verification queue as workshop vote records ("Font: confirm rare glyph instances").

One record per candidate instance (results_fontqa/v5/verify_queue/queue.csv), in the vote-pack contract of
scripts95/955_vote_pack.py (collection font_candidate, route /api/manuscripts/voynich/font-candidates/{key}):
  key      v5verify:<glyph>:<rank>          (a new key family: no existing record is touched)
  body     svg of the current (provisional) glyph, family, eva, glyph, version 5, status 'needs_verification',
           task 'Font: confirm rare glyph instances', instruction, sources = [the candidate crop + its page:line, box,
           round-112 label, template score, how it was found]
  vote     thumbs up = CONFIRM (this box holds this glyph), thumbs down = REJECT, a note beginning 'other:' = OTHER
           (a different glyph; name it).  scripts_fontqa/fq23_retrace_confirmed.py reads the votes and queue.csv.
Loci without a box (source c) have no crop; they go out as one record per glyph listing the page:lines to look at.

ADD-only: before each PUT the key is read (GET); a key that already exists is skipped, never overwritten.  Nothing is
deleted.  After publishing, every key is read back (GET) and counted.

Default is a dry run (writes results_fontqa/v6/queue_publish_dryrun.json, no network).  Publishing needs --publish
and the workshop token file (voyconfig / var/workshop-sync.token, API 127.0.0.1:8461 as scripts95/955_vote_pack.py).
usage: fq22_publish_queue.py [--publish]
"""
import csv
import importlib.util
import json
import pathlib
import sys
import urllib.error
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402

Q = K.OUT / "v5" / "verify_queue"
TASK = "Font: confirm rare glyph instances"
INSTRUCTION = ("Does the red box hold this glyph? Thumbs up = CONFIRM, thumbs down = REJECT, or write a note starting "
               "'other:' and name what it is. A glyph is retraced once it has 6 confirmed instances.")


def vote_pack_module():
    spec = importlib.util.spec_from_file_location("vp955", K.BASE / "scripts95" / "955_vote_pack.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def records():
    cands = json.loads((Q / "font_candidates_v5.json").read_text())["records"]
    svg = {c["glyph"]: c["svg"] for c in cands}
    rows = list(csv.DictReader(open(Q / "queue.csv")))
    out, loci = [], {}
    for r in rows:
        if r["source"].startswith("c"):
            loci.setdefault(r["glyph"], []).append(r["line"])
            continue
        out.append(dict(key=f"v5verify:{r['glyph']}:{r['rank']}", svg=svg.get(r["glyph"]), family="VoynichWorkshop", hand=None,
                        eva=r["eva"], glyph=r["glyph"], version=5, status="needs_verification", task=TASK, note=INSTRUCTION,
                        sources=[dict(folio=r["page"], line=r["line"], bbox=json.loads(r["box_page"]) if r["box_page"] else None,
                                      crop_png_url=r["crop"], label=r["label"], template_score=r["template_score"],
                                      source=r["source"], instance=r["instance"])]))
    for g, ls in loci.items():
        out.append(dict(key=f"v5verify:{g}:loci", svg=svg.get(g), family="VoynichWorkshop", hand=None, eva=g, glyph=g, version=5,
                        status="needs_location", task=TASK,
                        note="No located box: find the glyph by eye on these lines (" + ", ".join(ls) + ") and add it as a box.",
                        sources=[dict(folio=l.split(":")[0], line=l) for l in ls]))
    return out


def main():
    recs = records()
    publish = "--publish" in sys.argv[1:]
    log = dict(task=TASK, n_records=len(recs), publish=publish, keys=[r["key"] for r in recs])
    if not publish:
        K.dump(K.OUT / "v6" / "queue_publish_dryrun.json", dict(log, sample=recs[:3]))
        print("dry run:", len(recs), "records; nothing sent (use --publish)")
        return
    vp = vote_pack_module()
    added, skipped, failed = 0, 0, []
    for r in recs:
        path = vp.PATH_TMPL.format(key=urllib.parse.quote(r["key"], safe=""))
        try:
            vp._req("GET", path)
            skipped += 1                      # exists: never overwritten
            continue
        except urllib.error.HTTPError as ex:
            if ex.code != 404:
                failed.append((r["key"], ex.code))
                continue
        body = dict(r)
        body["sources"] = [{k: (vp._fit_png(v) if k == "crop_png_url" and v else v) for k, v in s.items() if v is not None}
                           for s in r["sources"]]
        try:
            vp._req("PUT", path, body)
            added += 1
        except Exception as ex:               # recorded; the run stops at the first transport failure
            failed.append((r["key"], str(ex)[:80]))
            break
    seen = 0
    for r in recs:
        try:
            vp._req("GET", vp.PATH_TMPL.format(key=urllib.parse.quote(r["key"], safe="")))
            seen += 1
        except Exception:
            pass
    log.update(added=added, skipped_existing=skipped, failed=failed[:10], read_back=seen)
    K.dump(K.OUT / "v6" / "queue_publish_log.json", log)
    print(log)


if __name__ == "__main__":
    main()
