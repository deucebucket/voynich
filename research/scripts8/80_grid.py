#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 8, Part A: the combination grid.

Owner's correction to round 7: he did not mean STRIP the affixes off; he meant
the affixes COMBINE with cores interchangeably (chedy becomes chein, chey,
cheaiin, cheey: same frame, shuffled endings). This script measures the
combination structure directly.

DECOMPOSITION (stated exactly): round 7's lenient23 greedy inventory (affix
glyph lengths 2..3, first 40 chosen affixes, recomputed here with round 7's
own code and asserted identical to results7/affixes.json), split into
prefixes and suffixes. Each word is decomposed with round 7's strip machinery
(scripts7/71_strip.py strip_word): longest matching inventory prefix, then
longest matching inventory suffix on the remainder, each strip required to
leave >= 1 glyph of core. Corpora: voynich, latin (Bede), italian (Dante),
each with its OWN round 7 inventory and the same machinery.

MEASURES:
- core x suffix matrix over tokens with a suffix hit: distinct cores,
  distinct suffixes, attested (core, suffix) pairs vs full product, fill rate.
- prefix x core matrix over tokens with a prefix hit, same construction.
- per-core suffix profile for cores with >= 10 tokens (in the suffix
  subpopulation): number of distinct suffixes per core, suffix entropy,
  evenness H / log2(k).
- NULL: suffix labels permuted across suffix-bearing tokens, preserving core
  assignment per token and both marginals; 100 draws, seed 20261118.
  Fill rate, distinct-suffixes-per-core, and paradigm clustering recomputed
  per draw.
- paradigm clustering: mean pairwise Jaccard of suffix sets over frequent
  cores, all pairs and conditioned on pairs sharing >= 1 suffix.

PRE-REGISTERED PREDICTIONS (written before running):
P1. Voynich fill will be far below 1 in absolute terms and below its
    permutation null (suffix choice depends on the core) -- but Latin will
    also fall below its null. Fill alone does not discriminate.
P2. The discriminator is paradigm clustering: Latin's conditional Jaccard
    (cores sharing one ending tend to share others -- declension classes)
    will sit ABOVE its null band. Voynich's will sit at or inside its null
    band (no paradigm classes), if the parts are shuffled by stock, not
    grammar.
P3. Distinct suffixes per frequent core: Latin stems paradigm-sized
    (median ~4-8); Voynich cores fewer (median ~2-3) and more skewed.
P4. Voynich per-core suffix evenness will be lower than Latin's (one
    dominant ending per core, e.g. -dy hogging its row).
"""
import json, collections, math, pathlib, random

BASE = pathlib.Path(__file__).resolve().parent.parent
corpora = json.load(open(BASE / "data" / "corpora2.json"))
stored7 = json.load(open(BASE / "results7" / "affixes.json"))
NAMES = ["voynich", "latin", "italian"]
MAXLEN = 3
SEED = 20261118
NDRAW = 100
MINCORE = 10

# ---- round 7 code, copied verbatim from scripts7/70_affixes.py ----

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
        "_chosen40": chosen[:40],
    }

# ---- round 7 strip machinery, copied from scripts7/71_strip.py ----

def strip_word(w, prefixes, suffixes):
    core = w
    p_hit = s_hit = None
    for p in sorted(prefixes, key=len, reverse=True):
        if len(p) < len(core) and core[:len(p)] == p:
            core = core[len(p):]
            p_hit = p
            break
    for s in sorted(suffixes, key=len, reverse=True):
        if len(s) < len(core) and core[-len(s):] == s:
            core = core[:-len(s)]
            s_hit = s
            break
    return core, p_hit, s_hit

# ---- grid statistics ----

def _med(x):
    if not x:
        return None
    x = sorted(x)
    m = len(x) // 2
    return x[m] if len(x) % 2 else (x[m - 1] + x[m]) / 2


def _kbucket(k):
    return "1" if k == 1 else "2" if k == 2 else "3" if k == 3 else \
        "4" if k == 4 else "5" if k == 5 else "6-10" if k <= 10 else ">10"


def suffix_stats(core_seq, suf_seq):
    """core_seq / suf_seq: parallel lists over suffix-bearing tokens."""
    pairs = set(zip(core_seq, suf_seq))
    cores = set(core_seq)
    sufs = set(suf_seq)
    fill = len(pairs) / max(1, len(cores) * len(sufs))
    per_core = collections.defaultdict(collections.Counter)
    for c, s in zip(core_seq, suf_seq):
        per_core[c][s] += 1
    freq = {c: cnt for c, cnt in per_core.items() if sum(cnt.values()) >= MINCORE}
    ks = sorted(len(cnt) for cnt in freq.values())
    ents, evens = [], []
    for cnt in freq.values():
        tot = sum(cnt.values())
        h = -sum((v / tot) * math.log2(v / tot) for v in cnt.values())
        ents.append(h)
        if len(cnt) >= 2:
            evens.append(h / math.log2(len(cnt)))
    fsets = {c: set(cnt) for c, cnt in freq.items()}
    fl = list(fsets)
    jac_all, jac_cond = [], []
    for i in range(len(fl)):
        for j in range(i + 1, len(fl)):
            a, b = fsets[fl[i]], fsets[fl[j]]
            inter = len(a & b)
            jac_all.append(inter / len(a | b))
            if inter >= 1:
                jac_cond.append(inter / len(a | b))
    return {
        "n_tokens": len(core_seq),
        "n_cores": len(cores),
        "n_suffixes": len(sufs),
        "attested_pairs": len(pairs),
        "product": len(cores) * len(sufs),
        "fill_rate": round(fill, 5),
        "n_freq_cores": len(freq),
        "distinct_suf_per_freq_core": {
            "median": _med(ks),
            "mean": round(sum(ks) / len(ks), 2) if ks else None,
            "max": max(ks) if ks else None,
            "hist": dict(collections.Counter(_kbucket(k) for k in ks)),
        },
        "suffix_entropy_bits_freq_cores": {
            "median": round(_med(ents), 3) if ents else None,
            "mean": round(sum(ents) / len(ents), 3) if ents else None,
        },
        "suffix_evenness_freq_cores": {
            "median": round(_med(evens), 3) if evens else None,
            "mean": round(sum(evens) / len(evens), 3) if evens else None,
            "n_cores_k_ge2": len(evens),
        },
        "jaccard_all_pairs": round(sum(jac_all) / len(jac_all), 4) if jac_all else None,
        "jaccard_conditional": round(sum(jac_cond) / len(jac_cond), 4) if jac_cond else None,
        "n_core_pairs": len(jac_all),
        "n_core_pairs_sharing": len(jac_cond),
    }


def null_band(core_seq, suf_seq, rng):
    keys = ("fill_rate", "k_median", "jaccard_all_pairs", "jaccard_conditional")
    draws = {k: [] for k in keys}
    sufs = list(suf_seq)
    for _ in range(NDRAW):
        perm = sufs[:]
        rng.shuffle(perm)
        st = suffix_stats(core_seq, perm)
        draws["fill_rate"].append(st["fill_rate"])
        draws["k_median"].append(st["distinct_suf_per_freq_core"]["median"])
        draws["jaccard_all_pairs"].append(st["jaccard_all_pairs"])
        draws["jaccard_conditional"].append(st["jaccard_conditional"])
    out = {}
    for k, v in draws.items():
        vv = [x for x in v if x is not None]
        vs = sorted(vv)
        mean = sum(vv) / len(vv)
        sd = (sum((x - mean) ** 2 for x in vv) / len(vv)) ** 0.5
        out[k] = {"mean": round(mean, 5), "sd": round(sd, 5),
                  "p2_5": round(vs[int(0.025 * len(vs))], 5),
                  "p97_5": round(vs[min(len(vs) - 1, int(0.975 * len(vs)))], 5)}
    out["_draws"] = draws
    return out


def p_in_direction(obs, draw_vals, null_mean):
    """One-sided empirical p: fraction of draws at least as far from the null
    mean as the observation, in the observation's direction."""
    if obs is None:
        return None
    if obs >= null_mean:
        return round(sum(1 for x in draw_vals if x is not None and x >= obs) / NDRAW, 3)
    return round(sum(1 for x in draw_vals if x is not None and x <= obs) / NDRAW, 3)


def main():
    results = {}
    exhibits = {}
    for name in NAMES:
        words = [tuple(t["u"]) for t in corpora[name]["tokens"]]
        raw = [t["w"] for t in corpora[name]["tokens"]]
        g = greedy_lenient(words, 2)
        assert g["inventory_at_40"] == stored7[name]["section2_lenient23"]["inventory_at_40"], \
            f"inventory mismatch for {name}"
        chosen = g.pop("_chosen40")
        prefixes = [a for k, a in chosen if k == "pre"]
        suffixes = [a for k, a in chosen if k == "suf"]
        print(f"== {name}: inventory verified, {len(prefixes)} prefixes, "
              f"{len(suffixes)} suffixes ==", flush=True)

        dec = [strip_word(w, prefixes, suffixes) for w in words]
        n_pre = sum(1 for _, p, _ in dec if p)
        n_suf = sum(1 for _, _, s in dec if s)
        n_both = sum(1 for _, p, s in dec if p and s)
        n_neither = sum(1 for _, p, s in dec if not p and not s)

        cs_core = ["".join(c) for c, _, s in dec if s]
        cs_suf = ["".join(s) for _, _, s in dec if s]
        obs = suffix_stats(cs_core, cs_suf)
        rng = random.Random(SEED)
        nb = null_band(cs_core, cs_suf, rng)
        draws = nb.pop("_draws")
        null_cmp = {}
        for stat in ("fill_rate", "jaccard_all_pairs", "jaccard_conditional"):
            null_cmp[stat] = {**nb[stat], "observed": obs[stat],
                              "p_in_observed_direction": p_in_direction(
                                  obs[stat], draws[stat], nb[stat]["mean"])}
        null_cmp["k_median"] = {**nb["k_median"],
                                "observed": obs["distinct_suf_per_freq_core"]["median"],
                                "p_in_observed_direction": p_in_direction(
                                    obs["distinct_suf_per_freq_core"]["median"],
                                    draws["k_median"], nb["k_median"]["mean"])}

        pc_pre = ["".join(p) for _, p, _ in dec if p]
        pc_core = ["".join(c) for c, p, _ in dec if p]
        pc_pairs = set(zip(pc_pre, pc_core))
        prefix_matrix = {
            "n_tokens": len(pc_pre),
            "n_prefixes": len(set(pc_pre)),
            "n_cores": len(set(pc_core)),
            "attested_pairs": len(pc_pairs),
            "product": len(set(pc_pre)) * len(set(pc_core)),
            "fill_rate": round(len(pc_pairs) / max(1, len(set(pc_pre)) * len(set(pc_core))), 5),
        }

        results[name] = {
            "inventory": {"prefixes": ["".join(p) for p in prefixes],
                          "suffixes": ["".join(s) for s in suffixes]},
            "decomposition_coverage": {
                "n_tokens": len(words),
                "pct_prefix_hit": round(100 * n_pre / len(words), 2),
                "pct_suffix_hit": round(100 * n_suf / len(words), 2),
                "pct_both": round(100 * n_both / len(words), 2),
                "pct_neither": round(100 * n_neither / len(words), 2),
                "n_core_types_all": len(set("".join(c) for c, _, _ in dec)),
            },
            "core_x_suffix": obs,
            "core_x_suffix_null": null_cmp,
            "prefix_x_core": prefix_matrix,
        }
        print(f"  fill {obs['fill_rate']} (null mean {null_cmp['fill_rate']['mean']}), "
              f"jac_cond {obs['jaccard_conditional']} (null {null_cmp['jaccard_conditional']['mean']}), "
              f"k median {obs['distinct_suf_per_freq_core']['median']} "
              f"(null {null_cmp['k_median']['mean']})", flush=True)

        if name == "voynich":
            type_dec = {}
            type_count = collections.Counter()
            for w, r, d in zip(words, raw, dec):
                type_dec[r] = d
                type_count[r] += 1
            che_types = sorted([r for r in type_count if r.startswith("che")],
                               key=lambda r: -type_count[r])
            che_rows, che_cores = [], []
            for r in che_types[:20]:
                c, p, s = type_dec[r]
                che_rows.append({
                    "word": r, "count": type_count[r],
                    "prefix": "".join(p) if p else None,
                    "core": "".join(c),
                    "suffix": "".join(s) if s else None,
                    "surface_remainder_after_che": r[3:],
                })
                che_cores.append("".join(c))
            core_suf_counts = collections.defaultdict(collections.Counter)
            for c, s in zip(cs_core, cs_suf):
                core_suf_counts[c][s] += 1
            core_tot = collections.Counter(cs_core)

            def core_row(core):
                return {"core": core, "n_tokens_with_suffix": core_tot[core],
                        "suffix_set": [[s, n] for s, n in core_suf_counts[core].most_common()]}
            exhibits["voynich"] = {
                "che_family_top_types": che_rows,
                "rows_for_che_cores": [core_row(c) for c in dict.fromkeys(che_cores)],
                "top_cores_overall": [core_row(c) for c, _ in core_tot.most_common(5)],
            }
    results["exhibit"] = exhibits
    out = BASE / "results8" / "grid.json"
    out.parent.mkdir(exist_ok=True)
    json.dump(results, open(out, "w"), indent=1)
    print("wrote", out)


if __name__ == "__main__":
    main()
