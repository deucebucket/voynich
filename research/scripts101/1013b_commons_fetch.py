#!/usr/bin/env python3
"""Round 101: download the original files listed in a 1013a metadata JSON into <outdir>/nNN.<ext> (sorted title
order) and check each against the Commons SHA-1.  Uses plain curl; slow and polite (errors -> back off).
Usage: python3 -I 1013b_commons_fetch.py <meta.json> <outdir>"""
import sys, json, hashlib, pathlib, time, subprocess
d = json.load(open(sys.argv[1])); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
index = {}
for i, (t, v) in enumerate(sorted(d.items())):
    f = out / f"n{i:02d}.{t.rsplit('.', 1)[1].lower()}"
    for a in range(8):
        if f.exists() and hashlib.sha1(f.read_bytes()).hexdigest() == v["sha1"]:
            break
        r = subprocess.run(["curl", "-s", "-f", "-o", str(f), v["url"]])     # plain curl, its own User-Agent
        if r.returncode:
            print("retry", t[5:60], r.returncode, flush=True); time.sleep(30 * (a + 1))
        time.sleep(10)
    ok = f.exists() and hashlib.sha1(f.read_bytes()).hexdigest() == v["sha1"]
    index[f.name] = {"title": t, "sha1_ok": ok}
    print(f.name, ok, t[5:80], flush=True)
(out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1))
