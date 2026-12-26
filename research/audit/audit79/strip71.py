#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 7, section 3: the strip test.

Learn each corpus's top 15 prefixes + top 15 suffixes (glyph lengths 1..3, by
token coverage, same counting as section 1). Strip each word: longest matching
inventory prefix, then longest matching inventory suffix on the remainder, each
strip required to leave >= 1 glyph of core. Recompute on the core stream:
glyph H2, neighbor diversity (round 2 definition), one-edit adjacency,
mean word length, plus core type counts and strip statistics.
Baselines (unstripped) computed with identical code for internal consistency.
A >= 3-glyph-words-only variant reports H2 / one-edit / mean length on the
subsequence of tokens whose original word has >= 3 glyphs.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json, collections, math, pathlib, sys

BASE = main_root()
sys.path.insert(0, str(BASE / "scripts"))
from vstats import bigram_conditional_entropy, near_duplicate_rate

corpora = json.load(open(BASE / "data" / "corpora2.json"))
NAMES = ["voynich", "latin", "italian", "generated", "shuffled"]
MINTOK = 5


def top_affixes(words, side, topn=15):
    counts = collections.Counter()
    for w in words:
        for L in (1, 2, 3):
            if len(w) >= L:
                counts[w[:L] if side == "pre" else w[-L:]] += 1
    # rank distinct affixes by coverage; an affix string of one length only
    return [a for a, _ in counts.most_common(topn)]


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


def neighbor_div_median(words_str, breaks):
    """Round 2 definition: types with count >= MINTOK, (left_div+right_div)/2,
    pairs across page breaks excluded; median across types."""
    counts = collections.Counter(words_str)
    left_obs, right_obs = collections.Counter(), collections.Counter()
    left_set, right_set = collections.defaultdict(set), collections.defaultdict(set)
    br = set(breaks)
    n = len(words_str)
    for i, w in enumerate(words_str):
        if i > 0 and i not in br:
            left_obs[w] += 1
            left_set[w].add(words_str[i - 1])
        if i < n - 1 and (i + 1) not in br:
            right_obs[w] += 1
            right_set[w].add(words_str[i + 1])
    divs = []
    for w, c in counts.items():
        if c < MINTOK:
            continue
        ld = len(left_set[w]) / left_obs[w] if left_obs[w] else 0.0
        rd = len(right_set[w]) / right_obs[w] if right_obs[w] else 0.0
        divs.append((ld + rd) / 2)
    divs.sort()
    if not divs:
        return None
    m = len(divs) // 2
    return divs[m] if len(divs) % 2 else (divs[m - 1] + divs[m]) / 2


def stream_metrics(unit_words, breaks):
    glyphs = [g for w in unit_words for g in w]
    strs = ["".join(w) for w in unit_words]
    return {
        "H2": round(bigram_conditional_entropy(glyphs), 3),
        "neighbor_div_median": (round(neighbor_div_median(strs, breaks), 4)
                                if neighbor_div_median(strs, breaks) is not None else None),
        "one_edit_pct": round(100 * near_duplicate_rate(unit_words), 2),
        "mean_len": round(sum(len(w) for w in unit_words) / len(unit_words), 3),
        "n_types": len(set(strs)),
        "n_tokens": len(unit_words),
    }


def main():
    results = {}
    for name in NAMES:
        corp = corpora[name]
        toks = corp["tokens"]
        breaks = corp["page_breaks"]
        words = [tuple(t["u"]) for t in toks]
        prefixes = top_affixes(words, "pre")
        suffixes = top_affixes(words, "suf")
        cores, n_changed, n_both, n_pre_only, n_suf_only = [], 0, 0, 0, 0
        for w in words:
            core, p, s = strip_word(w, prefixes, suffixes)
            cores.append(core)
            if p and s:
                n_both += 1
            elif p:
                n_pre_only += 1
            elif s:
                n_suf_only += 1
            if core != w:
                n_changed += 1
        base = stream_metrics(words, breaks)
        core_m = stream_metrics(cores, breaks)
        # >=3-glyph variant: subsequence of tokens with original length >= 3
        idx = [i for i, w in enumerate(words) if len(w) >= 3]
        sub_base = [words[i] for i in idx]
        sub_core = [cores[i] for i in idx]
        def sub_metrics(ws):
            glyphs = [g for w in ws for g in w]
            return {
                "H2": round(bigram_conditional_entropy(glyphs), 3),
                "one_edit_pct": round(100 * near_duplicate_rate(ws), 2),
                "mean_len": round(sum(len(w) for w in ws) / len(ws), 3),
                "n_tokens": len(ws),
            }
        entry = {
            "strip_inventory": {
                "prefixes": ["".join(p) for p in prefixes],
                "suffixes": ["".join(s) for s in suffixes],
            },
            "strip_stats": {
                "pct_tokens_changed": round(100 * n_changed / len(words), 2),
                "pct_both_sides": round(100 * n_both / len(words), 2),
                "pct_prefix_only": round(100 * n_pre_only / len(words), 2),
                "pct_suffix_only": round(100 * n_suf_only / len(words), 2),
                "core_types": len(set("".join(c) for c in cores)),
                "word_types": len(set("".join(w) for w in words)),
            },
            "baseline": base,
            "cores": core_m,
            "ge3_baseline": sub_metrics(sub_base),
            "ge3_cores": sub_metrics(sub_core),
        }
        results[name] = entry
        print(f"== {name} ==")
        print(f"  base : H2 {base['H2']} div {base['neighbor_div_median']} "
              f"1ed {base['one_edit_pct']}% len {base['mean_len']} types {base['n_types']}")
        print(f"  cores: H2 {core_m['H2']} div {core_m['neighbor_div_median']} "
              f"1ed {core_m['one_edit_pct']}% len {core_m['mean_len']} types {core_m['n_types']}")
        print(f"  changed {entry['strip_stats']['pct_tokens_changed']}% "
              f"(both {entry['strip_stats']['pct_both_sides']}%)", flush=True)
    out = BASE / "results7" / "strip.json"
    json.dump(results, open(out, "w"), indent=1)
    print("wrote", out)


if __name__ == "__main__":
    main()
