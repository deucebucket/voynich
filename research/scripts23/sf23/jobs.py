"""Job definition, worker and the resumable pool runner.
A job is (corpus, U, S, R, P, H, cond, seed): P 0 = baseline, 1 = symmetric, 2 = forward;
cond real / wl (within-line unit shuffle) / wp (within-page unit shuffle) / timm /
ww (diagnostic: whole words shuffled within the line, sub-word units only)."""
import json, os, sys, time, multiprocessing as mp
from . import streams, sentences, splits, nulls, reference, cell

CHOICES = {"k": 8, "splitter": (1, 1)}   # overwritten from results23/dev_choices.json
_REFS, _CACHE = {}, {}


def load_choices(path):
    if os.path.exists(path):
        c = json.load(open(path))
        CHOICES["k"], CHOICES["splitter"] = int(c["k"]), tuple(c["splitter"])


def tokens_for(corpus, U):
    key = ("tok", corpus, U == "U4")
    if key not in _CACHE:
        if corpus == "voy":
            t = streams.voynich_tokens()
            _CACHE[("rate",)] = streams.uncertain_rate(t)
            t = streams.merge_uncertain(t) if U == "U4" else t
        elif corpus in ("bede", "bede_sub"):
            import lib10
            t = lib10.load_corpus("latin_bede", seg="natural")
            t = lib10.substitution_encrypt(t, seed=1)[0] if corpus == "bede_sub" else t
            par = 0
            for x in t:
                par += bool(x["pi"])
                x["par"] = par
        else:
            lang, _, split = corpus.partition("@")   # "it" = eval split at Voynich size, "it@dev" = whole dev split
            t = streams.treebank_tokens(lang, split, None) if split else streams.treebank_tokens(lang)
            if U == "U4":
                if ("rate",) not in _CACHE:
                    _CACHE[("rate",)] = streams.uncertain_rate(streams.voynich_tokens())
                t = streams.random_joins(t, _CACHE[("rate",)])
        _CACHE[key] = t
    return _CACHE[key]


def stream_for(corpus, U):
    key = ("st", corpus, U)
    if key not in _CACHE:
        _CACHE[key] = streams.build(tokens_for(corpus, U), U, CHOICES["splitter"])
    return _CACHE[key]


def ref_for(R, S, P, corpus):
    leave = corpus.split("@")[0] if corpus.split("@")[0] in ("la", "it", "en") else None
    key = (R, "S1" if S == "S4" else S, 2 if P == 0 else P, leave if R == "R1" else None)
    if key not in _REFS:
        _REFS[key] = reference.build(key[0], key[1], CHOICES["k"], key[2], key[3])
    return _REFS[key]


def warm_refs(jobs):
    """Build every reference in the parent so forked workers share them."""
    for c, U, S, R, P, H, cond, seed in jobs:
        ref_for(R, S, P, c)


def run_job(job):
    corpus, U, S, R, P, H, cond, seed = job
    t0 = time.time()
    st = stream_for(corpus, U)
    if cond == "timm":
        st = streams.build(nulls.timm_tokens(tokens_for(corpus, U), 3000 + seed), U, CHOICES["splitter"])
        sid = sentences.sent_ids(st, S, CHOICES["k"])
    else:
        key = ("sid", corpus, U, S)
        if key not in _CACHE:
            _CACHE[key] = sentences.sent_ids(st, S, CHOICES["k"])
        sid = _CACHE[key]
        if cond == "wl":
            st = nulls.shuffle_units(st, "line", 1000 + seed)
        elif cond == "wp":
            st = nulls.shuffle_units(st, "page", 2000 + seed)
        elif cond == "ww":
            st = nulls.shuffle_words(st, 4000 + seed)
    mA, mB = splits.masks(st, H, seed)
    res = cell.run_pair(st, sid, mA, mB, R, P, ref_for(R, S, P, corpus), seed)
    res["job"] = list(job)
    res["sec"] = round(time.time() - t0, 2)
    return res


def _safe(job):
    try:
        return run_job(job)
    except Exception as e:  # recorded, never silently dropped
        return {"job": list(job), "error": repr(e)}


def done_keys(path):
    keys = set()
    if os.path.exists(path):
        for line in open(path):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if "error" not in r:
                keys.add(tuple(r["job"]))
    return keys


def run(jobs, path, procs=None, log=None):
    """Run the jobs not yet in `path` (JSONL, appended as they finish)."""
    have = done_keys(path)
    todo = [j for j in jobs if tuple(j) not in have]
    log = log or sys.stderr
    print(f"{time.strftime('%H:%M:%S')} {len(jobs)} jobs, {len(have & set(map(tuple, jobs)))} done, {len(todo)} to run", file=log, flush=True)
    if not todo:
        return
    warm_refs(todo)
    t0, n = time.time(), 0
    os.nice(19) if os.nice(0) < 19 else None
    with mp.get_context("fork").Pool(procs or os.cpu_count()) as pool, open(path, "a") as out:
        for res in pool.imap_unordered(_safe, todo, chunksize=1):
            out.write(json.dumps(res) + "\n")
            out.flush()
            n += 1
            if n % 200 == 0 or n == len(todo):
                el = time.time() - t0
                print(f"{time.strftime('%H:%M:%S')} {n}/{len(todo)} elapsed {el/60:.1f} min, eta {el/n*(len(todo)-n)/60:.1f} min",
                      file=log, flush=True)
