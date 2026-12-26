#!/usr/bin/env python3
"""Append the round-45 sets (data45/symbollab_sets.json) to data32/symbollab_sets.json (Symbol Lab file).
Base = the version on origin/main (so sets added by other rounds are kept); svg_path of the new items becomes ../data45/... (relative to data32/).
Re-runnable: sets with the same set_id are replaced."""
import json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
try:
    base = json.loads(subprocess.check_output(["git", "-C", str(BASE), "show", "origin/main:data32/symbollab_sets.json"]))
except Exception:
    base = json.load(open(BASE / "data32/symbollab_sets.json"))
new = json.load(open(BASE / "data45/symbollab_sets.json"))
ids = {s["set_id"] for s in new}
out = [s for s in base if s["set_id"] not in ids]
for s in new:
    s = dict(s); s["items"] = [dict(i, svg_path="../data45/" + i["svg_path"]) for i in s["items"]]; out.append(s)
json.dump(out, open(BASE / "data32/symbollab_sets.json", "w"), indent=1, ensure_ascii=False)
print([(s["set_id"], len(s["items"])) for s in out])
