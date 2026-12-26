#!/usr/bin/env python3
"""Round 106 T4 (Gemini #3): room left on line n vs length of the first word of line n+1.

rho_w = Pearson correlation of within-page centred ranks of (room_n, firstlen_{n+1}), pairs of
consecutive lines in one paragraph on one page.  Null: next lengths permuted within page (2,000);
page bootstrap CI (1,000).  Voynich image room from the R22 boxes (R47/R73 gap), text room from the
transcription; controls: WRAP sims (Bede, Dante on the R73 layout engine), natural line-broken
texts (German Herbarium, Della Pittura), SET (wrapped Bede with random line-initial words),
token-shuffled Voynich.  -> results106/t4_wrap.json
"""
import common106 as U
import random, collections
import numpy as np
import common73 as M
import common51 as K
import lib10 as L

log = U.Log("run1064_log.txt")
N_PERM, N_BOOT = 2000, 1000


def centred_ranks(v, pages):
    v = np.asarray(v, float)
    out = np.zeros(len(v))
    for p in np.unique(pages):
        s = pages == p
        x = v[s]
        r = np.argsort(np.argsort(x + 1e-9 * np.arange(len(x)), kind="stable"), kind="stable").astype(float)
        # average ties
        for val in np.unique(x):
            t = x == val
            r[t] = r[t].mean()
        out[s] = r - r.mean()
    return out


def rho_w(room, nxt, pages):
    a, b = centred_ranks(room, pages), centred_ranks(nxt, pages)
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 0 else float("nan")


def test(room, nxt, pages, seed):
    room, nxt, pages = np.asarray(room, float), np.asarray(nxt, float), np.asarray(pages)
    keep = np.array([(pages == p).sum() >= 3 for p in pages])
    room, nxt, pages = room[keep], nxt[keep], pages[keep]
    obs = rho_w(room, nxt, pages)
    rng = np.random.default_rng(seed)
    a = centred_ranks(room, pages)
    bq = centred_ranks(nxt, pages)
    groups = [np.where(pages == p)[0] for p in np.unique(pages)]
    da = np.sqrt((a * a).sum())
    db = np.sqrt((bq * bq).sum())
    null = np.empty(N_PERM)
    for s in range(N_PERM):
        b = bq.copy()
        for g in groups:
            b[g] = bq[g][rng.permutation(len(g))]
        null[s] = (a * b).sum() / (da * db)
    up = sorted(set(pages))
    boot = []
    for _ in range(N_BOOT):
        pick = rng.choice(len(up), len(up))
        idx = np.concatenate([groups[k] for k in pick])
        aa, bb = a[idx], bq[idx]
        boot.append((aa * bb).sum() / np.sqrt((aa * aa).sum() * (bb * bb).sum()))
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    return {"n_pairs": int(len(room)), "n_pages": len(up), "rho_w": obs, "null_mean": mu, "null_sd": sd,
            "z": (obs - mu) / sd, "p_one": float((1 + (null >= obs).sum()) / (N_PERM + 1)),
            "ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
            "spearman_raw": float(np.corrcoef(np.argsort(np.argsort(room)), np.argsort(np.argsort(nxt)))[0, 1]),
            "mean_next_len_by_room_third": thirds_means(room, nxt, pages)}


def thirds_means(room, nxt, pages):
    t = M.thirds(room, pages)
    return [float(nxt[t == k].mean()) if (t == k).any() else None for k in range(3)]


# ------------------------------------------------------------------ Voynich
def voynich_pairs(voy, rows):
    pos = {r["ln"]: i for i, r in enumerate(rows)}

    def nxt(i):
        if i + 1 >= len(rows):
            return None
        a, b = rows[i], rows[i + 1]
        ta, tb = voy[a["idx"][0]], voy[b["idx"][0]]
        if a["pg"] != b["pg"] or ta.get("par") != tb.get("par") or tb.get("lt", "paragraph") != "paragraph":
            return None
        return len(tb["u"])
    return pos, nxt


def voynich_image(voy, rows, recs):
    pos, nxt = voynich_pairs(voy, rows)
    R, N, P = [], [], []
    for x in recs:
        i = pos.get(x["ln"])
        if i is None:
            continue
        n = nxt(i)
        if n is None:
            continue
        R.append(x["gap"]); N.append(n); P.append(x["pg"])
    return R, N, P


def voynich_text(voy, rows):
    pos, nxt = voynich_pairs(voy, rows)
    bypg = collections.defaultdict(list)
    for r in rows:
        if r["eligible"]:
            bypg[r["pg"]].append(r["tot_raw"])
    p90 = {p: float(np.percentile(v, 90)) for p, v in bypg.items()}
    R, N, P = [], [], []
    for i, r in enumerate(rows):
        if not r["eligible"] or voy[r["idx"][0]].get("lt", "paragraph") != "paragraph":
            continue
        n = nxt(i)
        if n is None:
            continue
        R.append(p90[r["pg"]] - r["tot_raw"]); N.append(n); P.append(r["pg"])
    return R, N, P


# ------------------------------------------------------------------ controls
def wrap_sim(stream, seed, set_pool=None):
    rng = np.random.default_rng(seed)
    prng = random.Random(seed + 7)
    R, N, P = [], [], []
    pos = 0
    for page in M.page_structure():
        need = page["n_lines"]
        if need < 3:
            continue
        chunk = [(w, None) for w in stream[pos:pos + 40 * need]]
        lines, _ = M.wrap(chunk, page, 0, rng, jitter=1.0)
        lines = lines[:need]
        pos += sum(len(ln["words"]) for ln in lines)
        if pos > len(stream) - 5000:
            pos = 0
        firsts = [len(ln["words"][0][0]) for ln in lines]
        if set_pool is not None:
            firsts = [len(prng.choice(set_pool)) for _ in lines]
        for j in range(len(lines) - 1):
            ws = lines[j]["words"]
            tot = sum(len(u) for u, _ in ws) + len(ws) - 1
            R.append(lines[j]["cap_nom"] - tot); N.append(firsts[j + 1]); P.append(page["pg"])
    return R, N, P


def natural(name):
    toks = K.control(name)
    lines = collections.OrderedDict()
    for t in toks:
        lines.setdefault(t["ln"], []).append(t)
    ls = list(lines.values())
    bypg = collections.defaultdict(list)
    ln_len = [sum(len(t["u"]) for t in l) + len(l) - 1 for l in ls]
    for l, n in zip(ls, ln_len):
        bypg[l[0]["pg"]].append(n)
    p90 = {p: float(np.percentile(v, 90)) for p, v in bypg.items()}
    R, N, P = [], [], []
    for i in range(len(ls) - 1):
        a, b = ls[i], ls[i + 1]
        if a[0]["pg"] != b[0]["pg"] or a[0]["par"] != b[0]["par"] or b[0]["pi"]:
            continue
        R.append(p90[a[0]["pg"]] - ln_len[i]); N.append(len(b[0]["u"])); P.append(a[0]["pg"])
    return R, N, P


def main():
    voy, rows = M.voynich()
    _, allrecs = M.image_recs()
    out = {"prereg": "scripts106/PREREG106_COUPLING_STRUCTURE.md T4", "controls": {}, "voynich": {}}
    bede = [list(t["u"]) for t in L.load_corpus("latin_bede", seg="natural", version="10b")]
    dante = [list(t["u"]) for t in L.load_corpus("italian_dante", seg="natural", version="10b")]
    bede_init = [list(t["u"]) for t in L.load_corpus("latin_bede", seg="natural", version="10b") if t.get("nli")]
    C = out["controls"]
    C["PC_wrap_bede"] = test(*wrap_sim(bede, 1064), seed=10641)
    C["PC_wrap_dante"] = test(*wrap_sim(dante, 1065), seed=10642)
    C["PC_nat_herbarium_de"] = test(*natural("herbarium_de"), seed=10643)
    C["PC_nat_pittura_it"] = test(*natural("pittura_it"), seed=10644)
    C["NC_set_bede"] = test(*wrap_sim(bede, 1064, set_pool=bede_init), seed=10645)
    sh = L.shuffle_tokens(L.load_corpus("voynich_running", version="10b"), "within_page", 1066)
    shmap = {}
    for t in sh:
        shmap.setdefault(t["ln"], []).append(t)
    voy_sh = [dict(t) for t in voy]
    # shuffled Voynich: same rows, first token of each line taken from the shuffled corpus line
    first_sh = {ln: ts[0] for ln, ts in shmap.items()}
    for r in rows:
        i0 = r["idx"][0]
        f = first_sh.get(voy[i0]["ln"])
        if f is not None:
            voy_sh[i0] = dict(voy[i0], u=list(f["u"]))
    C["NC_shuffled_voynich_image"] = test(*voynich_image(voy_sh, rows, allrecs), seed=10646)
    for k, v in C.items():
        log(k, {x: v[x] for x in ("n_pairs", "rho_w", "z", "p_one", "ci95", "mean_next_len_by_room_third")})
    pos_ok = all(C[k]["rho_w"] >= 0.15 and C[k]["p_one"] < 0.01 for k in C if k.startswith("PC"))
    neg_ok = all(abs(C[k]["z"]) < 2.5 for k in C if k.startswith("NC"))
    out["gate"] = {"positives": pos_ok, "negatives": neg_ok, "pass": pos_ok and neg_ok}
    log("gate", out["gate"])
    V = out["voynich"]
    V["image_all_boxed"] = test(*voynich_image(voy, rows, allrecs), seed=10647)
    recs73 = [x for x in allrecs if x["indent"] <= 3.0]
    V["image_indent_le3"] = test(*voynich_image(voy, rows, recs73), seed=10648)
    V["text_all_pages"] = test(*voynich_text(voy, rows), seed=10649)
    for k, v in V.items():
        log("voynich", k, {x: v[x] for x in ("n_pairs", "n_pages", "rho_w", "z", "p_one", "ci95", "mean_next_len_by_room_third")})
    v = V["image_all_boxed"]
    lab = ("WRAP PRESENT" if v["rho_w"] >= 0.15 and v["p_one"] < 0.01 else "FALSIFIED (rho <= 0)" if v["rho_w"] <= 0
           else "WEAK" if v["p_one"] < 0.01 else "NOT SIGNIFICANT")
    out["voynich_label"] = lab
    out["verdict"] = lab if out["gate"]["pass"] else f"instrument not certified (descriptive: {lab})"
    log("verdict", out["verdict"])
    U.jdump(out, "t4_wrap.json")


if __name__ == "__main__":
    main()
