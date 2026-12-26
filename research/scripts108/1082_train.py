#!/usr/bin/env python3
"""Train one round-108 run, CPU only, resumable (checkpoint every epoch; synthetic runs every 1,000 lines).

    TRAIN_THREADS=2 nice -n 10 python3 scripts108/1082_train.py <run>

Runs (prereg): syn_big, syn_v1 (synthetic pretraining, one pass over 30,000 lines);
full, noline, nodata, noaug, nosyn, nomodel (leave one out); null0..null2 (shuffled labels);
ctl (Lima prints, positive control).
Rule: AdamW lr 1e-3 (5e-4 from a synthetic checkpoint), batch 1, clip 5, validation CER every epoch,
early stopping lag 4, min 6, max 12 epochs of 1,000 updates (nulls max 8); Deviation 1.  The test pages are never touched here.
Writes VAR/models/<run>/{best.pt,state.pt}, VAR/logs/<run>.log, results108/train_<run>.json.
"""
import json
import os
import random
import sys
import time

import numpy as np
import torch

import common108 as C
import crnn108 as N

# Deviation 1 (2026-11-22, before any v2 test reading; see REPORT108): the machine ran at load 27-30 from
# other jobs, so one big-model update took 1.26 s instead of the benchmarked 0.12 s and the preregistered
# budget (30,000 synthetic lines; epochs over the whole pool, max 40, lag 8) would have needed about a week.
# Now: 20,000 synthetic lines; an "epoch" = 1,000 updates drawn from a reshuffled pass over the training
# lines (every line is seen before any repeats); max 12 epochs (nulls 8), min 6, lag 4.  Round 46's v1
# reached its best validation after ~12,000 updates.  Same rule for every run.
MAX_EP, MIN_EP, LAG, CLIP = 12, 6, 4, 5.0
EPOCH_UPDATES = 1000
N_SYN = 20000
BASE_CFG = dict(crop="v2", pool="all", aug="v2", init="syn_big", arch="big", smooth=0.1, norm=True, vocab="v2",
                labels="true", max_ep=MAX_EP, kind="voy")
RUNS = {
    "full": {},
    "noline": dict(crop="r46"),
    "nodata": dict(pool="r46pages"),
    "noaug": dict(aug="light"),
    "nosyn": dict(init=None),
    "nomodel": dict(arch="v1", smooth=0.0, norm=False, vocab="all", init="syn_v1"),
    "null0": dict(labels="shuffle0", max_ep=8), "null1": dict(labels="shuffle1", max_ep=8),
    "null2": dict(labels="shuffle2", max_ep=8),
    "ctl": dict(kind="ctl", init=None, vocab="all", crop=None, pool=None),
    "syn_big": dict(kind="syn", init=None),
    "syn_v1": dict(kind="syn", init=None, arch="v1", smooth=0.0, norm=False, vocab="all"),
}
OFF = {k: i for i, k in enumerate(RUNS)}
R46_TRAIN = None


def cfg_of(run):
    c = dict(BASE_CFG)
    c.update(RUNS[run])
    return c


def lines108():
    return json.loads((C.RESULTS / "lines108.json").read_text())["lines"]


def vocab(kind, L):
    pool = [r["zl"] for r in L if r["split"] == "train"]
    if kind == "v2":
        return C.vocab_v2(pool)
    return sorted(set("".join(pool)))


def load_arr(crop, name):
    return np.load(C.VAR / "in" / crop / f"{name}.npy")


def shuffle_labels(items, seed):
    """derangement across pages: every line gets the label of a line on another page (round 46 rule)."""
    rng = random.Random(seed)
    n = len(items)
    for _ in range(1000):
        perm = list(range(n))
        rng.shuffle(perm)
        for i in range(n):
            if items[perm[i]][3] == items[i][3]:
                for _t in range(500):
                    o = rng.randrange(n)
                    if items[perm[o]][3] != items[i][3] and items[perm[i]][3] != items[o][3]:
                        perm[i], perm[o] = perm[o], perm[i]
                        break
        if all(items[perm[i]][3] != items[i][3] for i in range(n)):
            return [(a, b, items[perm[i]][2], p) for i, (a, b, _, p) in enumerate(items)]
    raise RuntimeError("no derangement")


def data(run, c, L, alphabet):
    """-> train, val lists of (name, array, label, page)."""
    if c["kind"] == "ctl":
        sys.path.insert(0, str(C.BASE / "scripts46"))
        import crnn46 as N46
        N46.CACHE = C.DATA_ROOT / "var" / "round46" / "cache64"
        N46.SILVER = C.DATA_ROOT / "var" / "ocr-models" / "work" / "train" / "silver"
        out = []
        for part in ("train", "val"):
            items = []
            for p in open(C.DATA_ROOT / "var" / "round46" / "splits" / f"ctl_{part}.lst").read().split():
                nm = os.path.basename(p)[:-4]
                lab = open(p[:-4] + ".gt.txt").read().strip()
                a, _ = N46.cached(nm, "ctl")
                items.append((nm, a.astype(np.float16), lab, nm.rsplit("_", 1)[0]))
            out.append(items)
        return out
    r46 = set(json.loads((C.R46 / "splits46.json").read_text())["voynich"]["train"]["pages"])
    tr, va = [], []
    for r in L:
        if r["split"] == "train" and (c["pool"] == "all" or r["page"] in r46):
            tr.append((r["name"], load_arr(c["crop"], r["name"]), C.map_label(r["zl"], alphabet), r["page"]))
        elif r["split"] == "val":
            va.append((r["name"], load_arr(c["crop"], r["name"]), C.map_label(r["zl"], alphabet), r["page"]))
    if c["labels"].startswith("shuffle"):
        k = int(c["labels"][-1])
        both = shuffle_labels(tr + va, C.SEED + 1000 + k)
        tr, va = both[:len(tr)], both[len(tr):]
    return tr, va


def evaluate(model, items, c2l, l2c):
    model.eval()
    e = n = 0
    with torch.no_grad():
        for _, a, lab, _ in items:
            x = torch.from_numpy(a.astype(np.float32))[None, None]
            pr = model(x).softmax(2)[0].numpy()
            h = "".join(l2c[l] for l, *_ in N.greedy(pr))
            e += C.lev(h, lab)
            n += len(lab)
    model.train()
    return e / max(1, n)


def main():
    run = sys.argv[1]
    c = cfg_of(run)
    smoke = os.environ.get("SMOKE") == "1"                # quick code check: tiny data, separate folders
    global N_SYN
    if smoke:
        N_SYN, c["max_ep"] = 40, 1
    torch.set_num_threads(int(os.environ.get("TRAIN_THREADS", "2")))
    seed = C.SEED + OFF[run]
    torch.manual_seed(seed)
    rng = random.Random(seed)
    L = lines108()
    if c["kind"] == "ctl":
        alphabet = None
    else:
        alphabet = vocab(c["vocab"], L)
    out = C.VAR / ("smoke" if smoke else "models") / run
    out.mkdir(parents=True, exist_ok=True)
    (C.VAR / "logs").mkdir(parents=True, exist_ok=True)
    log = open(C.VAR / "logs" / f"{run}{'_smoke' if smoke else ''}.log", "a")

    def say(**kw):
        kw["t"] = time.strftime("%H:%M:%S")
        log.write(json.dumps(kw) + "\n"); log.flush()

    if c["kind"] == "syn":
        tr, va = data("full", cfg_of("full") | dict(vocab=c["vocab"]), L, alphabet)
    else:
        tr, va = data(run, c, L, alphabet)
    if smoke:
        tr, va = tr[:30], va[:10]
    if alphabet is None:
        alphabet = sorted(set("".join(l for _, _, l, _ in tr)))
    c2l = {ch: i + 1 for i, ch in enumerate(alphabet)}
    l2c = {i: ch for ch, i in c2l.items()}
    model = N.CRNN(len(alphabet) + 1, c["arch"])
    lr = 1e-3
    if c["init"]:
        m0, a0, _ = N.load(out.parent / c["init"] / "best.pt")
        assert a0 == alphabet, "synthetic checkpoint alphabet differs"
        model.load_state_dict(m0.state_dict())
        lr = 5e-4
    opt = torch.optim.AdamW(model.parameters(), lr=lr)
    aug = N.aug_v2 if c["aug"] == "v2" else N.aug_light
    say(event="start", run=run, cfg=c, n_train=len(tr), n_val=len(va), alphabet=len(alphabet), lr=lr)

    def step(a, lab):
        x = torch.from_numpy(np.ascontiguousarray(aug(a.astype(np.float32), rng), dtype=np.float32))[None, None]
        tg = torch.tensor([c2l[ch] for ch in lab if ch in c2l])
        if len(tg) == 0:
            return None
        loss = N.loss_fn(model(x), tg, c["smooth"], c["norm"])
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), CLIP)
        opt.step()
        return float(loss.detach()) / (1 if c["norm"] else max(1, len(tg)))

    st_f = out / "state.pt"
    model.train()
    if c["kind"] == "syn":                                   # synthetic pretraining: one pass, resumable
        import synth108 as S
        gen = S.SynthGen(alphabet)
        i0, hist = 0, []
        if st_f.exists():
            st = torch.load(st_f, weights_only=False)
            model.load_state_dict(st["model"]); opt.load_state_dict(st["opt"]); i0 = st["i"]; hist = st["hist"]
            rng.setstate(st["rng"]); torch.set_rng_state(st["trng"])
            say(event="resumed", i=i0)
        tot, nb, t0 = 0.0, 0, time.time()
        for i in range(i0, N_SYN):
            a, lab = gen(i)
            v = step(a, lab)
            if v is not None:
                tot += v; nb += 1
            if (i + 1) % (10 if smoke else 1000) == 0 or i + 1 == N_SYN:
                cer = evaluate(model, va, c2l, l2c)
                hist.append(dict(i=i + 1, loss=tot / max(1, nb), val_cer=cer, secs=time.time() - t0))
                say(**hist[-1])
                tot, nb, t0 = 0.0, 0, time.time()
                torch.save(dict(model=model.state_dict(), opt=opt.state_dict(), i=i + 1, hist=hist,
                                rng=rng.getstate(), trng=torch.get_rng_state()), st_f)
        N.save(model, alphabet, out / "best.pt", dict(run=run, n_syn=N_SYN, val_cer=hist[-1]["val_cer"]))
        if not smoke:
            C.dump(C.RESULTS / f"train_{run}.json", dict(run=run, cfg=c, alphabet=[C.unit_disp(x) for x in alphabet],
                                                          history=hist, n_val=len(va)))
        say(event="DONE")
        return

    hist, best, best_ep, ep0 = [], 9.9, -1, 0
    st = {}
    if st_f.exists():
        st = torch.load(st_f, weights_only=False)
        model.load_state_dict(st["model"]); opt.load_state_dict(st["opt"])
        hist, best, best_ep, ep0 = st["hist"], st["best"], st["best_ep"], st["epoch"] + 1
        rng.setstate(st["rng"]); torch.set_rng_state(st["trng"])
        say(event="resumed", epoch=ep0)
    queue = st["queue"] if st_f.exists() and "queue" in st else []
    for ep in range(ep0, c["max_ep"]):
        t0, tot, nb = time.time(), 0.0, 0
        order = []
        while len(order) < (EPOCH_UPDATES if not smoke else len(tr)):
            if not queue:
                queue = list(range(len(tr)))
                rng.shuffle(queue)
            order.append(queue.pop())
        for i in order:
            _, a, lab, _ = tr[i]
            v = step(a, lab)
            if v is not None:
                tot += v; nb += 1
            if nb and nb % 500 == 0:
                say(epoch=ep, step=nb, loss=tot / nb)
        cer = evaluate(model, va, c2l, l2c)
        hist.append(dict(epoch=ep, loss=tot / max(1, nb), val_cer=cer, secs=time.time() - t0))
        if cer < best:
            best, best_ep = cer, ep
            N.save(model, alphabet, out / "best.pt", dict(epoch=ep, val_cer=cer, run=run))
        torch.save(dict(model=model.state_dict(), opt=opt.state_dict(), hist=hist, best=best, best_ep=best_ep,
                        epoch=ep, rng=rng.getstate(), trng=torch.get_rng_state(), queue=queue), st_f)
        say(**hist[-1])
        if ep + 1 >= MIN_EP and ep - best_ep >= LAG:
            break
    if smoke:
        say(event="DONE"); return
    C.dump(C.RESULTS / f"train_{run}.json", dict(run=run, cfg=c, alphabet=[C.unit_disp(x) for x in alphabet],
                                                  best_val_cer=best, best_epoch=best_ep, epochs_run=len(hist),
                                                  history=hist, n_train=len(tr), n_val=len(va)))
    say(event="DONE")


if __name__ == "__main__":
    main()
