#!/usr/bin/env python3
"""Round 51 Part B1-B3 (prereg scripts51/PREREG51_LINE_START_TWINS.md): qo/o and ch/sh twins
as a copying process. B1 distance to the nearest earlier twin (tokens, lines) vs identical
repeats; B2 direction; B3 line-position dependence. Null: 30 within-page shuffles.
Corpora: Voynich, Timm fake, every round-51 simulator (seed 0), round-47 gsc_EO (seed 0).
Output: results51/twins.json
"""
import sys, time, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common51 as K  # noqa: E402

C, L = K.C, K.L
S36 = C.S36
N_SHUF = 30
SEED0 = 5130
CLOSE = 3


def twin_map(tokens):
    pairs = S36.find_pairs(tokens, C.SWAPS2)
    tw = collections.defaultdict(set)
    kind = {}
    for nm, (ps, _) in pairs.items():
        for a, b in ps:
            tw[a].add(b)
            tw[b].add(a)
            kind[(a, b)] = kind[(b, a)] = nm
    return tw, kind


def slots(tokens):
    """slot per token: 'first' (eligible-line first word), 'middle', 'last' (eligible lines), None."""
    s = [None] * len(tokens)
    for idx in K.eligible_lines(tokens):
        s[idx[0]] = "first"
        s[idx[-1]] = "last"
        for i in idx[1:-1]:
            s[i] = "middle"
    return s


def events(tokens, tw, kind, freq, slot):
    """Walk pages; for every token find nearest earlier twin and nearest earlier identical."""
    lnid = K.C.C19.Text(tokens).ln
    tw_d, tw_l, id_d, id_l = [], [], [], []
    later_rarer, o_first, n_qo = 0, 0, 0
    close_n = 0
    slot_tot = collections.Counter()
    slot_hit = collections.Counter()
    first_occ = {}   # (page, pair) -> first form
    cur, last = None, {}
    for i, t in enumerate(tokens):
        if t["pg"] != cur:
            cur, last = t["pg"], {}
        w = t["w"]
        best = None
        for b in tw.get(w, ()):
            j = last.get(b)
            if j is not None and (best is None or j > best):
                best = j
        if w in tw:
            for b in tw[w]:
                first_occ.setdefault((cur, min(w, b), max(w, b)), w)
        if best is not None:
            dl = int(lnid[i] - lnid[best])
            tw_d.append(i - best)
            tw_l.append(dl)
            if dl <= CLOSE:
                close_n += 1
                wb = tokens[best]["w"]
                later_rarer += int(freq[w] < freq[wb])
                if kind[(w, wb)] == "qo/o":
                    n_qo += 1
                    o_first += int(tokens[best]["u"][0] == "o")
        j = last.get(w)
        if j is not None:
            id_d.append(i - j)
            id_l.append(int(lnid[i] - lnid[j]))
        s = slot[i]
        if s is not None:
            slot_tot[s] += 1
            if best is not None and int(lnid[i] - lnid[best]) <= CLOSE:
                slot_hit[s] += 1
        last[w] = i
    # first occurrence on page = more frequent form?
    fo = [int(freq[f] >= freq[(set(k[1:]) - {f}).pop()]) for k, f in first_occ.items()
          if k[1] != k[2] and _both(tokens_pages_cache, k)]
    out = {
        "n_twin_events": len(tw_d),
        "twin_median_tokens": float(np.median(tw_d)) if tw_d else float("nan"),
        "twin_share_le1line": float(np.mean(np.array(tw_l) <= 1)) if tw_l else float("nan"),
        "twin_share_same_line": float(np.mean(np.array(tw_l) == 0)) if tw_l else float("nan"),
        "ident_median_tokens": float(np.median(id_d)) if id_d else float("nan"),
        "ident_share_le1line": float(np.mean(np.array(id_l) <= 1)) if id_l else float("nan"),
        "close_pairs": close_n,
        "later_rarer_share": later_rarer / close_n if close_n else float("nan"),
        "qo_o_earlier_is_o_share": o_first / n_qo if n_qo else float("nan"),
        "first_occ_more_frequent_share": float(np.mean(fo)) if fo else float("nan"),
    }
    for s in ("first", "middle", "last"):
        out[f"slot_rate_{s}"] = slot_hit[s] / slot_tot[s] if slot_tot[s] else float("nan")
    out["slot_first_minus_middle"] = out["slot_rate_first"] - out["slot_rate_middle"]
    out["slot_last_minus_middle"] = out["slot_rate_last"] - out["slot_rate_middle"]
    return out


tokens_pages_cache = {}


def _both(_, key):
    pg, a, b = key
    s = tokens_pages_cache.get(pg, set())
    return a in s and b in s


KEYS = ["twin_median_tokens", "twin_share_le1line", "twin_share_same_line", "ident_median_tokens", "ident_share_le1line",
        "later_rarer_share", "qo_o_earlier_is_o_share", "first_occ_more_frequent_share",
        "slot_rate_first", "slot_rate_middle", "slot_rate_last", "slot_first_minus_middle", "slot_last_minus_middle"]


def analyse(tokens):
    global tokens_pages_cache
    tokens_pages_cache = collections.defaultdict(set)
    for t in tokens:
        tokens_pages_cache[t["pg"]].add(t["w"])
    tw, kind = twin_map(tokens)
    freq = collections.Counter(t["w"] for t in tokens)
    slot = slots(tokens)
    obs = events(tokens, tw, kind, freq, slot)
    nulls = collections.defaultdict(list)
    for s in range(N_SHUF):
        sh = L.shuffle_tokens(tokens, "within_page", SEED0 + s)
        r = events(sh, tw, kind, freq, slots(sh))
        for k in KEYS:
            nulls[k].append(r[k])
    out = {"obs": obs, "null": {}}
    for k in KEYS:
        v = np.array(nulls[k], float)
        mu, sd = float(np.nanmean(v)), float(np.nanstd(v, ddof=1))
        out["null"][k] = {"mean": mu, "sd": sd, "z": (obs[k] - mu) / sd if sd > 0 else float("nan"),
                          "ratio": obs[k] / mu if mu else float("nan")}
    return out


def main():
    import sim51 as M
    import sim47 as H
    t0 = time.time()
    res = {}
    todo = [("voynich", lambda: K.with_par(K.voynich())), ("timm", K.timm),
            ("r47_gsc_EO", lambda: K.with_par(H.make("gsc_EO", 0)))]
    todo += [(s[0], (lambda n=s[0]: K.with_par(M.make(n, 0)))) for s in M.SETTINGS]
    for name, fn in todo:
        res[name] = analyse(fn())
        o, n = res[name]["obs"], res[name]["null"]
        print(f"{name:18s} twin med {o['twin_median_tokens']:.0f} (null {n['twin_median_tokens']['mean']:.1f}) "
              f"le1 {o['twin_share_le1line']:.3f} (z {n['twin_share_le1line']['z']:+.1f}) ident le1 {o['ident_share_le1line']:.3f} "
              f"(z {n['ident_share_le1line']['z']:+.1f}) rarer {o['later_rarer_share']:.3f} (z {n['later_rarer_share']['z']:+.1f}) "
              f"o-first {o['qo_o_earlier_is_o_share']:.3f} (z {n['qo_o_earlier_is_o_share']['z']:+.1f}) "
              f"slot f/m/l {o['slot_rate_first']:.3f}/{o['slot_rate_middle']:.3f}/{o['slot_rate_last']:.3f} "
              f"f-m z {n['slot_first_minus_middle']['z']:+.1f} [{time.time()-t0:.0f}s]", flush=True)
    K.jdump(res, K.RES / "twins.json")


if __name__ == "__main__":
    main()
