#!/usr/bin/env python3
"""Round 80: build every text (common80.build_all) and write a manifest -> results80/texts_manifest.json."""
import collections, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import common80 as C


def main():
    T = C.build_all()
    man = {}
    for name, (grp, ls) in T.items():
        par = collections.Counter((l["pg"], l["par"]) for l in ls)
        man[name] = {"group": grp, "lines": len(ls), "pages": len({l["pg"] for l in ls}),
                     "bifolia": len({l["bif"] for l in ls}), "paragraphs": len(par),
                     "median_par_lines": float(np.median(list(par.values()))),
                     "words_per_line": round(sum(len(l["words"]) for l in ls) / len(ls), 2),
                     "sample": [" ".join("".join(w) for w in l["words"]) for l in ls[:3]]}
        print(name, man[name]["group"], man[name]["lines"], man[name]["paragraphs"], man[name]["median_par_lines"],
              man[name]["words_per_line"], flush=True)
    C.jdump(man, C.RES / "texts_manifest.json")


if __name__ == "__main__":
    main()
