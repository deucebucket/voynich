"""Test 2a: dispersion of rare words and 'headword echo' of paragraph-first words.

dispersion_stat  (nulls: global / within_section for page level, within_page for
                 paragraph and line level)
    c2_same_page   share of twice-only types whose two tokens share a page
    c2_adj_page    ... lie on the same or neighbouring pages
    c2_same_par    ... share a paragraph        c2_same_line  ... share a line
    c35_pages      mean (distinct pages / count) over types with count 3 to 5
echo_stat_pi     paragraph-first words (nulls: within_page, same_line_position,
                 pi_swap_section, global)
    echo_par       share whose word occurs again in the body of its own paragraph
    echo_page      share whose word occurs elsewhere on its own page
    echo_adj       share whose word occurs elsewhere on its own or a neighbouring page
    pi_again       share whose word is also the first word of another paragraph
"""
from collections import defaultdict

from .common import page_order, par_ids


def dispersion_stat(tokens):
    order = page_order(tokens)
    pid = par_ids(tokens)
    occ = defaultdict(list)
    for i, t in enumerate(tokens):
        occ[t["w"]].append(i)
    n2 = sp = ap = spar = sl = 0
    acc, n35 = 0.0, 0
    for idxs in occ.values():
        c = len(idxs)
        if c == 2:
            a, b = tokens[idxs[0]], tokens[idxs[1]]
            n2 += 1
            d = abs(order[a["pg"]] - order[b["pg"]])
            sp += d == 0
            ap += d <= 1
            spar += d == 0 and pid[idxs[0]] is not None and pid[idxs[0]] == pid[idxs[1]]
            sl += a["ln"] == b["ln"]
        elif 3 <= c <= 5:
            n35 += 1
            acc += len({tokens[i]["pg"] for i in idxs}) / c
    return {"c2_same_page": sp / n2, "c2_adj_page": ap / n2, "c2_same_par": spar / n2,
            "c2_same_line": sl / n2, "c35_pages": acc / n35}


def echo_stat_pi(tokens):
    order = page_order(tokens)
    pid = par_ids(tokens)
    by_par, by_page, pi_words = defaultdict(lambda: defaultdict(int)), defaultdict(lambda: defaultdict(int)), defaultdict(int)
    for i, t in enumerate(tokens):
        by_page[order[t["pg"]]][t["w"]] += 1
        if pid[i] is not None:
            by_par[(t["pg"], pid[i])][t["w"]] += 1
        if t["pi"]:
            pi_words[t["w"]] += 1
    n = e_par = e_page = e_adj = again = 0
    for i, t in enumerate(tokens):
        if not t["pi"]:
            continue
        n += 1
        w, p = t["w"], order[t["pg"]]
        e_par += by_par[(t["pg"], pid[i])][w] > 1
        here = by_page[p][w] > 1
        e_page += here
        e_adj += here or by_page.get(p - 1, {}).get(w, 0) > 0 or by_page.get(p + 1, {}).get(w, 0) > 0
        again += pi_words[w] > 1
    return {"echo_par": e_par / n, "echo_page": e_page / n, "echo_adj": e_adj / n,
            "pi_again": again / n, "n_pi": float(n)}


def start_bound_stat(tokens):
    """Is there a vocabulary bound to paragraph starts?  (Post hoc, added after the
    first results; no pre-registered criterion.)
    bound_share     over types with count >= 2 and at least one paragraph-first token:
                    paragraph-first tokens / all tokens of those types
    only_start_n    number of types with count >= 2 found ONLY as paragraph-first words
    multi_start_n   number of types that start two or more paragraphs"""
    from collections import Counter
    cnt = Counter(t["w"] for t in tokens)
    pic = Counter(t["w"] for t in tokens if t["pi"])
    types = [w for w in pic if cnt[w] >= 2]
    tot = sum(cnt[w] for w in types)
    return {"bound_share": sum(pic[w] for w in types) / tot if tot else float("nan"),
            "only_start_n": float(sum(1 for w in types if cnt[w] == pic[w])),
            "multi_start_n": float(sum(1 for c in pic.values() if c >= 2))}
