#!/usr/bin/env python3
"""Round 7, sections 1, 2, 4: affix inventories, template coverage, positional profile.

Corpora: voynich, latin (Bede), italian (Dante), generated (fake), shuffled.
Units: token['u'] glyph lists (EVA glyphs for Voynich-family, letters for Latin/Italian).

Section 1: prefix/suffix inventories for lengths 1,2,3: top 15 by token coverage,
cumulative coverage of top 5 / top 15. Computed on all words and on words >= 3 glyphs.
Section 2: greedy template coverage. Criteria:
  - lenient: word decomposes if it has a chosen proper prefix OR a chosen proper
    suffix (other slot free), leaving a nonempty core. Run with affix lengths 1..3
    and again with lengths 2..3 (single letters make the lenient test near-trivial;
    the 2..3 run is the discriminating one).
  - strict: word decomposes iff it has BOTH a chosen proper prefix AND a chosen
    proper suffix with len(p)+len(s) < len(word). Greedy bootstraps with a
    partner-potential score when no candidate completes a pair yet.
  Records token/type coverage at inventory sizes 10/20/40 and the smallest size
  reaching 80% / 95% token coverage.
Section 4: positional glyph profile: per glyph, share of occurrences that are
word-initial / word-medial / word-final (length-1 words counted as initial),
plus an occurrence-weighted position-boundness index (mean of max share).
"""
import json, collections, pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
corpora = json.load(open(BASE / "data" / "corpora2.json"))
NAMES = ["voynich", "latin", "italian", "generated", "shuffled"]
MAXLEN = 3


def words_of(name):
    return [tuple(t["u"]) for t in corpora[name]["tokens"]]


def affix_counts(words, side, L):
    c = collections.Counter()
    denom = 0
    for w in words:
        if len(w) >= L:
            denom += 1
            c[w[:L] if side == "pre" else w[-L:]] += 1
    return c, denom


def section1(words):
    out = {}
    for variant, minlen in (("all", 0), ("ge3", 3)):
        sub = [w for w in words if len(w) >= minlen]
        v = {"n_tokens": len(sub)}
        for side in ("pre", "suf"):
            sd = {}
            for L in (1, 2, 3):
                c, denom = affix_counts(sub, side, L)
                top = c.most_common(15)
                tot = max(denom, 1)
                sd[str(L)] = {
                    "denominator_tokens": denom,
                    "top15": [["".join(a), n, round(100 * n / tot, 2)] for a, n in top],
                    "cum_top5_pct": round(100 * sum(n for _, n in top[:5]) / tot, 2),
                    "cum_top15_pct": round(100 * sum(n for _, n in top) / tot, 2),
                    "n_distinct": len(c),
                }
            v[side] = sd
        out[variant] = v
    return out


def build_index(words, min_affix_len):
    type_counts = collections.Counter(words)
    types = list(type_counts)
    aff_of = {}
    cand_types = collections.defaultdict(list)
    for i, w in enumerate(types):
        lst = []
        for L in range(min_affix_len, min(MAXLEN, len(w) - 1) + 1):
            lst.append(("pre", w[:L]))
            lst.append(("suf", w[-L:]))
        aff_of[i] = lst
        for a in lst:
            cand_types[a].append(i)
    return type_counts, types, aff_of, cand_types


def greedy_lenient(words, min_affix_len, max_steps=400):
    type_counts, types, aff_of, cand_types = build_index(words, min_affix_len)
    total_tokens = sum(type_counts.values())
    total_types = len(types)
    covered = [False] * total_types
    gain = {a: sum(type_counts[types[i]] for i in idxs) for a, idxs in cand_types.items()}
    chosen, cov_tok, cov_typ = [], 0, 0
    traj, traj_typ, size_at = {}, {}, {}
    targets = {10, 20, 40}
    for step in range(1, max_steps + 1):
        a, g = max(gain.items(), key=lambda kv: (kv[1], len(kv[0][1]), kv[0][0], kv[0][1]))
        if g <= 0:
            break
        chosen.append(a)
        gain[a] = -1
        for i in cand_types[a]:
            if not covered[i]:
                covered[i] = True
                cov_tok += type_counts[types[i]]
                cov_typ += 1
                for a2 in aff_of[i]:
                    if gain.get(a2, -1) >= 0:
                        gain[a2] -= type_counts[types[i]]
        n = len(chosen)
        if n in targets:
            traj[n] = cov_tok / total_tokens
            traj_typ[n] = cov_typ / total_types
        pct = cov_tok / total_tokens
        if pct >= 0.80 and "80" not in size_at:
            size_at["80"] = n
        if pct >= 0.95 and "95" not in size_at:
            size_at["95"] = n
        if pct >= 0.999:
            break
    return {
        "criterion": "lenient",
        "affix_lengths": f"{min_affix_len}..3",
        "token_cov_at": {str(k): round(v, 4) for k, v in sorted(traj.items())},
        "type_cov_at": {str(k): round(v, 4) for k, v in sorted(traj_typ.items())},
        "type_cov_final": round(cov_typ / total_types, 4),
        "size_at_80pct_tokens": size_at.get("80"),
        "size_at_95pct_tokens": size_at.get("95"),
        "final_size": len(chosen),
        "final_token_cov": round(cov_tok / total_tokens, 4),
        "inventory_at_40": [[k, "".join(x)] for k, x in chosen[:40]],
        "len1_in_first40": sum(1 for _, x in chosen[:40] if len(x) == 1),
    }


def greedy_strict(words, max_steps=400):
    type_counts, types, aff_of, cand_types = build_index(words, 1)
    total_tokens = sum(type_counts.values())
    total_types = len(types)
    INF = 99
    best_pre = [INF] * total_types
    best_suf = [INF] * total_types
    covered = [False] * total_types
    # shortest pool affix on each side per type (for partner potential)
    min_pre = [min((len(a) for k, a in aff_of[i] if k == "pre"), default=INF) for i in range(total_types)]
    min_suf = [min((len(a) for k, a in aff_of[i] if k == "suf"), default=INF) for i in range(total_types)]
    chosen, chosen_set = [], set()
    cov_tok = 0
    traj, traj_typ, size_at = {}, {}, {}
    targets = {10, 20, 40}

    def real_gain(a):
        kind, aff = a
        la = len(aff)
        g = 0
        for i in cand_types[a]:
            if covered[i]:
                continue
            other = best_suf[i] if kind == "pre" else best_pre[i]
            new = min(best_pre[i], la) if kind == "pre" else min(best_suf[i], la)
            if new + other < len(types[i]):
                g += type_counts[types[i]]
        return g

    def potential(a):
        kind, aff = a
        la = len(aff)
        g = 0
        for i in cand_types[a]:
            if covered[i]:
                continue
            other_min = min_suf[i] if kind == "pre" else min_pre[i]
            if la + other_min < len(types[i]):
                g += type_counts[types[i]]
        return g

    for step in range(1, max_steps + 1):
        cands = [a for a in cand_types if a not in chosen_set]
        if not cands:
            break
        scored = [(real_gain(a), a) for a in cands]
        g, a = max(scored, key=lambda kv: (kv[0], len(kv[1][1]), kv[1][0], kv[1][1]))
        if g <= 0:
            scored = [(potential(a), a) for a in cands]
            g, a = max(scored, key=lambda kv: (kv[0], len(kv[1][1]), kv[1][0], kv[1][1]))
            if g <= 0:
                break
        chosen.append(a)
        chosen_set.add(a)
        kind, aff = a
        la = len(aff)
        for i in cand_types[a]:
            if kind == "pre":
                best_pre[i] = min(best_pre[i], la)
            else:
                best_suf[i] = min(best_suf[i], la)
            if not covered[i] and best_pre[i] + best_suf[i] < len(types[i]):
                covered[i] = True
                cov_tok += type_counts[types[i]]
        n = len(chosen)
        if n in targets:
            traj[n] = cov_tok / total_tokens
            traj_typ[n] = sum(covered) / total_types
        pct = cov_tok / total_tokens
        if pct >= 0.80 and "80" not in size_at:
            size_at["80"] = n
        if pct >= 0.95 and "95" not in size_at:
            size_at["95"] = n
        if pct >= 0.999:
            break
    return {
        "criterion": "strict",
        "affix_lengths": "1..3",
        "token_cov_at": {str(k): round(v, 4) for k, v in sorted(traj.items())},
        "type_cov_at": {str(k): round(v, 4) for k, v in sorted(traj_typ.items())},
        "type_cov_final": round(sum(covered) / total_types, 4),
        "size_at_80pct_tokens": size_at.get("80"),
        "size_at_95pct_tokens": size_at.get("95"),
        "final_size": len(chosen),
        "final_token_cov": round(cov_tok / total_tokens, 4),
        "inventory_at_40": [[k, "".join(x)] for k, x in chosen[:40]],
        "len1_in_first40": sum(1 for _, x in chosen[:40] if len(x) == 1),
    }


def section4(words):
    occ = collections.Counter()
    pos = collections.defaultdict(lambda: [0, 0, 0])  # initial, medial, final
    for w in words:
        L = len(w)
        for i, g in enumerate(w):
            occ[g] += 1
            if i == 0:
                pos[g][0] += 1
            elif i == L - 1:
                pos[g][2] += 1
            else:
                pos[g][1] += 1
    rows = []
    for g, n in occ.most_common(12):
        a, m, f = pos[g]
        rows.append({
            "glyph": g, "occurrences": n,
            "pct_initial": round(100 * a / n, 1),
            "pct_medial": round(100 * m / n, 1),
            "pct_final": round(100 * f / n, 1),
        })
    tot = 0
    acc = 0.0
    for g, n in occ.items():
        if n >= 50:
            a, m, f = pos[g]
            acc += n * (max(a, m, f) / n)
            tot += n
    return {
        "top_glyphs": rows,
        "boundness_weighted": round(acc / tot, 4) if tot else None,
        "n_glyphs_ge50": sum(1 for n in occ.values() if n >= 50),
        "inventory_size": len(occ),
    }


def main():
    results = {}
    for name in NAMES:
        words = words_of(name)
        print(f"== {name}: {len(words)} tokens ==", flush=True)
        entry = {
            "n_tokens": len(words),
            "n_types": len(set(words)),
            "section1": section1(words),
            "section4": section4(words),
        }
        for key, fn in (("section2_lenient", lambda: greedy_lenient(words, 1)),
                        ("section2_lenient23", lambda: greedy_lenient(words, 2)),
                        ("section2_strict", lambda: greedy_strict(words))):
            r = fn()
            entry[key] = r
            print(f"  {key}: cov@10/20/40 {r['token_cov_at']}, size@80 {r['size_at_80pct_tokens']}, "
                  f"size@95 {r['size_at_95pct_tokens']}, final {r['final_token_cov']} @ {r['final_size']}",
                  flush=True)
        results[name] = entry
    out = BASE / "results7" / "affixes.json"
    out.parent.mkdir(exist_ok=True)
    json.dump(results, open(out, "w"), indent=1)
    print("wrote", out)


if __name__ == "__main__":
    main()
