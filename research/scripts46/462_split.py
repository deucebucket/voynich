#!/usr/bin/env python3
"""Page-level splits (fixed seed) and the shuffled-label null training sets.

Voynich: each page gets its majority (hand, section) stratum.  Test = ceil(0.17 * n) pages of
every stratum (at least 1), validation (early stopping only) = round(0.10 * n) of the rest
(at least 1 when the stratum has >= 4 pages), train = the rest.  Lines whose ZL text holds '?'
are dropped from every list.
Control: the same rule with the book as the stratum, on columns.
Null sets (seeds 0..N_NULL-1): the train+val lines keep their images but each line receives the
ZL label of another train+val line from a DIFFERENT page (random derangement across pages);
the null model never sees a true label.  Test lists are unchanged (true labels).

Writes var/round46/splits/*.lst, var/round46/null<k>/ (image symlinks + shuffled .gt.txt),
results46/splits46.json.
"""
import collections
import json
import math
import os
import random
import common46 as C

N_NULL = 3


def split_pages(page_stratum, seed):
    rng = random.Random(seed)
    by = collections.defaultdict(list)
    for p, s in sorted(page_stratum.items()):
        by[s].append(p)
    test, val = [], []
    for s, ps in sorted(by.items()):
        ps = sorted(ps)
        rng.shuffle(ps)
        nt = max(1, math.ceil(0.17 * len(ps)))
        nv = max(1, round(0.10 * len(ps))) if len(ps) >= 4 else 0
        test += ps[:nt]
        val += ps[nt:nt + nv]
    train = sorted(set(page_stratum) - set(test) - set(val))
    return sorted(train), sorted(val), sorted(test)


def write_lst(path, files):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{f}\n" for f in files))


def main():
    L = json.loads((C.RESULTS / "lines46.json").read_text())["lines"]
    L = [l for l in L if not l["zl_q"] and l["zl"]]
    strat = {}
    for p in {l["page"] for l in L}:
        c = collections.Counter(f"h{l['hd']}|{l['se']}" for l in L if l["page"] == p)
        strat[p] = c.most_common(1)[0][0]
    tr, va, te = split_pages(strat, C.SEED)
    SP = C.VAR / "splits"
    lines_dir = C.VAR / "lines"
    sets = {}
    for nm, pages in (("train", tr), ("val", va), ("test", te)):
        files = [str(lines_dir / f"{l['name']}.png") for l in L if l["page"] in pages]
        write_lst(SP / f"voy_{nm}.lst", files)
        sets[nm] = dict(pages=pages, n_lines=len(files),
                        strata=dict(collections.Counter(strat[p] for p in pages)))

    # control
    CL = json.loads((C.RESULTS / "control_lines46.json").read_text())["lines"]
    cstrat = {r["page"]: r["book"] for r in CL}
    ctr, cva, cte = split_pages(cstrat, C.SEED)
    csets = {}
    for nm, pages in (("train", ctr), ("val", cva), ("test", cte)):
        files = [str(C.VAR / "control_lines" / f"{r['name']}.png") for r in CL if r["page"] in pages]
        write_lst(SP / f"ctl_{nm}.lst", files)
        csets[nm] = dict(n_pages=len(pages), n_lines=len(files), strata=dict(collections.Counter(cstrat[p] for p in pages)))

    # nulls
    pool = [l for l in L if l["page"] in set(tr) | set(va)]
    nulls = {}
    for k in range(N_NULL):
        rng = random.Random(C.SEED + 1000 + k)
        for _ in range(1000):
            perm = list(range(len(pool)))
            rng.shuffle(perm)
            bad = [i for i, j in enumerate(perm) if pool[i]["page"] == pool[j]["page"]]
            for i in bad:                       # repair same-page draws by swapping
                for _t in range(200):
                    o = rng.randrange(len(pool))
                    if pool[i]["page"] != pool[perm[o]]["page"] and pool[o]["page"] != pool[perm[i]]["page"]:
                        perm[i], perm[o] = perm[o], perm[i]
                        break
            if all(pool[i]["page"] != pool[j]["page"] for i, j in enumerate(perm)):
                break
        d = C.VAR / f"null{k}"
        d.mkdir(parents=True, exist_ok=True)
        for i, l in enumerate(pool):
            img = d / f"{l['name']}.png"
            if img.is_symlink() or img.exists():
                img.unlink()
            os.symlink(lines_dir / f"{l['name']}.png", img)
            (d / f"{l['name']}.gt.txt").write_text(pool[perm[i]]["zl"])
        for nm, pages in (("train", tr), ("val", va)):
            write_lst(SP / f"null{k}_{nm}.lst", [str(d / f"{l['name']}.png") for l in pool if l["page"] in pages])
        nulls[k] = dict(same_page_pairs=sum(pool[i]["page"] == pool[j]["page"] for i, j in enumerate(perm)),
                        identical_labels=sum(pool[i]["zl"] == pool[j]["zl"] for i, j in enumerate(perm)))
    C.dump(C.RESULTS / "splits46.json", dict(seed=C.SEED, rule="test ceil(17%) / val round(10%) of pages per stratum",
                                             page_strata=strat, voynich=sets, control=csets, nulls=nulls,
                                             dropped_q_lines=sum(1 for l in json.loads((C.RESULTS / 'lines46.json').read_text())['lines'] if l['zl_q'] or not l['zl'])))
    print(json.dumps(dict(voy={k: (len(v["pages"]), v["n_lines"], v["strata"]) for k, v in sets.items()},
                          ctl={k: (v["n_pages"], v["n_lines"]) for k, v in csets.items()}, nulls=nulls), indent=1))


if __name__ == "__main__":
    main()
