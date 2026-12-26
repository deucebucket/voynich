#!/usr/bin/env python3
"""Round 104 step 1: the generator grid.  usage: 1041_grid.py <bede|dante> [seeds=30]
One JSON per setting in results104/grid_<text>/ (resumable: existing files are skipped; checkpoint)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"
import sys, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib104 as X

def main():
    text = sys.argv[1]
    nseed = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    plain, lang = X.source(text)
    d = X.RES / f"grid_{text}"
    d.mkdir(parents=True, exist_ok=True)
    S = X.build_settings()
    if len(sys.argv) > 3 and sys.argv[3] == "rev":
        S = S[::-1]
    for s in S:
        f = d / f"{s['name']}.json"
        if f.exists() or (d / (s["name"] + ".lock")).exists():
            continue
        (d / (s["name"] + ".lock")).write_text("x")
        t0 = time.time()
        runs = []
        for seed in range(1, nseed + 1):
            runs.append(X.panel(X.encipher(plain, s["spec"], 1040000 + seed, lang)))
        X.jdump({"setting": s, "text": text, "seeds": list(range(1, nseed + 1)), "runs": runs}, f)
        print(text, s["name"], round(time.time() - t0), "s", flush=True)

if __name__ == "__main__":
    main()
