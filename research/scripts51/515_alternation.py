#!/usr/bin/env python3
"""Round 51 deviation D1 (added 2026-11-21 after the prereg, at the coordinator's request; issue #240,
exploratory in round 50): do consecutive lines avoid starting with the same glyph?

Pairs: lines k and k+1 on the same page, both paragraph text, neither paragraph-initial (main),
first words without @ units. Statistic: share of pairs whose first words share the first unit.
Null: first units permuted among the non-paragraph-initial lines of the same page (pair structure
fixed), 2,000 permutations; z, ratio, two-sided p. Lags 2-4 the same way. Also: all lines incl.
paragraph starts; per Currier, hand, section; identical first word; second-word first unit (is the
effect specific to the line start?); excluding first words with a line-initial-excess unit
(p pch dch tch t s y d) and excluding the round-51 A1 enriched types (vocabulary/prefix check);
first unit of the remainder after the first unit (prefix check).
Controls: Bede, Dante, encrypted Bede, Timm fake, shuffled Voynich, real-line texts, and ALT (positive):
shuffled Voynich where each eligible line gets, with prob 0.5, an opening sign from {p,t,s,d,y}
different from the previous line's first unit.
Output: results51/alternation.json
"""
import sys, json, random, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common51 as K  # noqa: E402

L = K.L
N_PERM = 2000
EXCESS = {"p", "pch", "dch", "tch", "t", "s", "y", "d"}


def alt_scribe():
    toks = K.shuffled()
    rng = random.Random(K.SHUF_SEED + 13)
    prev_first, prev_pg = None, None
    for idx in L.groups(toks, "ln"):
        t = toks[idx[0]]
        if t["pg"] != prev_pg:
            prev_first, prev_pg = None, t["pg"]
        if not t.get("pi") and len(idx) >= 3 and rng.random() < 0.5:
            choices = [u for u in K.SIGN_UNITS if u != prev_first]
            w = [K.SIGN_W[K.SIGN_UNITS.index(u)] for u in choices]
            t["u"] = [rng.choices(choices, weights=w)[0]] + t["u"]
            t["w"] = "".join(t["u"])
        prev_first = t["u"][0]
    return toks


def line_rows(tokens, key_fn, include_pi=False):
    """Per page: list of (line position k, key) for lines that qualify."""
    pages = collections.defaultdict(list)
    for k, idx in enumerate(L.groups(tokens, "ln")):
        t0 = tokens[idx[0]]
        if t0.get("lt", "paragraph") != "paragraph" or any(x.startswith("@") for x in t0["u"]):
            continue
        if t0.get("pi") and not include_pi:
            continue
        v = key_fn(tokens, idx)
        if v is None:
            continue
        pages[t0["pg"]].append((k, v))
    return pages


def repeat_test(pages, lag=1, seed=5150, n_perm=N_PERM, sel=None):
    """sel(page, i, j) optional filter on pair indices (applied to observed pairs; same pairs under perm)."""
    groups, pairs = [], []
    for pg, rows in pages.items():
        ks = [k for k, _ in rows]
        pos = {k: i for i, k in enumerate(ks)}
        pp = [(pos[k], pos[k + lag]) for k in ks if k + lag in pos]
        if not pp:
            continue
        vals = np.array([hash(v) for _, v in rows])
        groups.append((vals, np.array(pp)))
    n = sum(len(p) for _, p in groups)
    if n < 30:
        return {"n_pairs": n}

    def stat(perms):
        s = 0
        for (vals, pp), pm in zip(groups, perms):
            v = vals if pm is None else vals[pm]
            s += int((v[pp[:, 0]] == v[pp[:, 1]]).sum())
        return s / n

    obs = stat([None] * len(groups))
    rng = np.random.default_rng(seed + lag)
    null = np.array([stat([rng.permutation(len(v)) for v, _ in groups]) for _ in range(n_perm)])
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    return {"n_pairs": n, "obs": obs, "null_mean": mu, "null_sd": sd, "z": (obs - mu) / sd if sd > 0 else None,
            "ratio": obs / mu if mu else None,
            "p": float((np.sum(np.abs(null - mu) >= abs(obs - mu) - 1e-12) + 1) / (n_perm + 1))}


def first_unit(t, idx):
    return t[idx[0]]["u"][0]


def full_battery(tokens, strata=False, enriched=()):
    out = {}
    pg = line_rows(tokens, first_unit)
    out["first_unit_lag1"] = repeat_test(pg, 1)
    for lag in (2, 3, 4):
        out[f"first_unit_lag{lag}"] = repeat_test(pg, lag)
    out["first_unit_lag1_incl_pi"] = repeat_test(line_rows(tokens, first_unit, include_pi=True), 1)
    out["first_word_lag1"] = repeat_test(line_rows(tokens, lambda t, i: t[i[0]]["w"]), 1)
    out["second_word_unit_lag1"] = repeat_test(line_rows(tokens, lambda t, i: t[i[1]]["u"][0] if len(i) >= 2 else None), 1)
    out["last_word_last_unit_lag1"] = repeat_test(line_rows(tokens, lambda t, i: t[i[-1]]["u"][-1]), 1)
    out["first_unit_lag1_no_excess"] = repeat_test(
        line_rows(tokens, lambda t, i: None if t[i[0]]["u"][0] in EXCESS else t[i[0]]["u"][0]), 1)
    if enriched:
        out["first_unit_lag1_no_enriched"] = repeat_test(
            line_rows(tokens, lambda t, i: None if t[i[0]]["w"] in enriched else t[i[0]]["u"][0]), 1)
    out["remainder_first_unit_lag1"] = repeat_test(
        line_rows(tokens, lambda t, i: t[i[0]]["u"][1] if len(t[i[0]]["u"]) >= 2 else None), 1)
    if strata:
        st = {}
        for key, vals in (("cu", ["A", "B"]), ("hd", ["1", "2", "3", "4", "5"]),
                          ("se", ["herbal", "stars", "biological", "pharmaceutical"])):
            for v in vals:
                sub = [t for t in tokens if t.get(key) == v]
                st[f"{key}={v}"] = repeat_test(line_rows(sub, first_unit), 1, n_perm=1000)
        out["strata"] = st
    return out


def main():
    A = json.load(open(K.RES / "partA.json")) if (K.RES / "partA.json").exists() else None
    enriched = set()
    if A:
        enriched = {e["word"] for e in A["corpora"]["voynich"]["A1_eligible"]["enriched"]}
    res = {"enriched_used": sorted(enriched)}
    names = ["voynich", "shuffled", "timm", "latin_bede", "italian_dante", "encrypted_bede",
             "coloquios_pt", "herbarium_de", "pliny_la", "pittura_it", "ALT"]
    for nm in names:
        tok = alt_scribe() if nm == "ALT" else K.control(nm)
        r = full_battery(tok, strata=(nm == "voynich"), enriched=enriched if nm == "voynich" else ())
        res[nm] = r
        a = r["first_unit_lag1"]
        print(f"{nm:15s} lag1 {a.get('obs', float('nan')):.3f} null {a.get('null_mean', float('nan')):.3f} z {a.get('z') or 0:+.1f} | "
              + " ".join(f"L{l} z {r[f'first_unit_lag{l}'].get('z') or 0:+.1f}" for l in (2, 3, 4))
              + f" | 2nd-word z {r['second_word_unit_lag1'].get('z') or 0:+.1f} noexcess z {r['first_unit_lag1_no_excess'].get('z') or 0:+.1f}",
              flush=True)
    K.jdump(res, K.RES / "alternation.json")


if __name__ == "__main__":
    main()
