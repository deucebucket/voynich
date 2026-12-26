"""Gold word-order facts from the dependency trees (the ground truth the fitted order is
compared against).  Uses syntactic words, punctuation ignored for positions."""
from collections import Counter


def order_stats(sent_iter):
    svo, sv, vo = Counter(), Counter(), Counter()
    root_pos = Counter()
    for s in sent_iter:
        words = [w for w in s["words"] if w[1] != "PUNCT"]
        if not words:
            continue
        kids = {}
        for wid, upos, head, dep in words:
            kids.setdefault(head, []).append((wid, dep))
        first, last = words[0][0], words[-1][0]
        for wid, upos, head, dep in words:
            if upos != "VERB":
                continue
            subj = [k for k, d in kids.get(wid, []) if d == "nsubj"]
            obj = [k for k, d in kids.get(wid, []) if d == "obj"]
            if subj:
                sv["SV" if subj[0] < wid else "VS"] += 1
            if obj:
                vo["OV" if obj[0] < wid else "VO"] += 1
            if subj and obj:
                order = "".join(x for _, x in sorted([(subj[0], "S"), (wid, "V"), (obj[0], "O")]))
                svo[order] += 1
            if dep == "root" and len(words) >= 3:
                root_pos["first" if wid == first else "last" if wid == last else "middle"] += 1

    def norm(c):
        t = sum(c.values())
        return {k: round(v / t, 4) for k, v in sorted(c.items(), key=lambda kv: -kv[1])} if t else {}
    out = {"svo_orders": norm(svo), "n_svo_clauses": sum(svo.values()), "subj_verb": norm(sv),
           "verb_obj": norm(vo), "root_verb_position": norm(root_pos)}
    out["dominant_order"] = next(iter(out["svo_orders"]), None)
    return out
