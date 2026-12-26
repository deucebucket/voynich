#!/usr/bin/env python3
"""Phase 1: UD treebanks -> data11/corpora/<name>.json.gz + results11/build_log.json.

Per treebank: read all splits, drop punctuation, keep surface tokens, attach coarse slots,
build documents / paragraph proxies (rolecons.segment), split documents into
eval / dev / struct, and record the gold word order and a discourse-coherence diagnostic.
"""
import gzip, json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rolecons import conllu, slots, segment, goldorder
from rolecons.paths import RAW, CORPORA, RESULTS
from rolecons.treebanks import TB

SPLIT_SEED = 2611  # re-drawn after the smoke tests touched the first eval split (seed 11) of it_isdt
N_EVAL, N_DEV = 40000, 20000


def build(name):
    tdir, prefix, order_class, rule, real_newpar, role = TB[name]
    sents, state, n = [], {}, 0
    files = [RAW / tdir / f"{prefix}-ud-{s}.conllu" for s in ("train", "dev", "test")]
    files = [f for f in files if f.exists()]
    order = goldorder.order_stats(s for f in files for s in conllu.read(f))
    for fi, f in enumerate(files):
        for s in conllu.read(f):
            n += 1
            stream, okey, real_doc, newpar = rule(s, fi, n, state)
            if not s["surf"]:
                continue
            sents.append({"stream": stream, "order": okey, "real_doc": real_doc, "newpar": newpar, "surf": s["surf"]})
    docs = segment.build_docs(sents, real_newpar)
    if role == "source":
        split = {"eval": [], "dev": [], "struct": list(range(len(docs)))}
    else:
        split = segment.split_docs(docs, SPLIT_SEED, N_EVAL, N_DEV)
    which = {i: k for k, v in split.items() for i in v}
    out, slot_counts = [], [0] * (slots.K + 1)
    for di, doc in enumerate(docs):
        for pi, par in enumerate(doc):
            for s in par:
                sl = [slots.slot_of(u, f) for _, u, f, _ in s["surf"]]
                for x in sl:
                    slot_counts[x] += 1
                out.append({"doc": di, "par": pi, "split": which[di], "w": [t[0] for t in s["surf"]],
                            "slot": sl, "upos": [t[1] for t in s["surf"]], "dep": [t[3] for t in s["surf"]]})
    ntok = sum(len(s["w"]) for s in out)
    par_sizes = sorted(sum(len(s["surf"]) for s in p) for d in docs for p in d)
    doc_sizes = sorted(segment.doc_tokens(d) for d in docs)
    sent_sizes = sorted(len(s["w"]) for s in out)
    med = lambda v: v[len(v) // 2] if v else 0
    log = {
        "treebank": tdir, "role": role, "textbook_order_class": order_class, "gold_order": order,
        "tokens": ntok, "sentences": len(out), "documents": len(docs),
        "paragraphs": sum(len(d) for d in docs),
        "real_documents": bool(sents and sents[0]["real_doc"]), "real_paragraphs": real_newpar,
        "median_sentence_tokens": med(sent_sizes), "median_paragraph_tokens": med(par_sizes),
        "median_document_tokens": med(doc_sizes),
        "split_tokens": {k: sum(segment.doc_tokens(docs[i]) for i in v) for k, v in split.items()},
        "split_docs": {k: len(v) for k, v in split.items()},
        "slot_share": {nm: round(slot_counts[i] / ntok, 4) for i, nm in enumerate(slots.SLOTS)},
        "misc_share": round(slot_counts[-1] / ntok, 4),
        "coherence": segment.coherence(docs),
    }
    with gzip.open(CORPORA / f"{name}.json.gz", "wt", encoding="utf-8") as f:
        json.dump({"name": name, "sents": out}, f, ensure_ascii=False)
    return log


if __name__ == "__main__":
    names = sys.argv[1:] or list(TB)
    logs = {}
    for nm in names:
        logs[nm] = build(nm)
        l = logs[nm]
        print(nm, l["tokens"], "tok", l["documents"], "docs", l["paragraphs"], "pars",
              "med s/p/d", l["median_sentence_tokens"], l["median_paragraph_tokens"], l["median_document_tokens"],
              "| coh", round(l["coherence"]["ratio"], 2), "|", l["gold_order"]["dominant_order"],
              l["gold_order"]["svo_orders"], l["split_tokens"], flush=True)
    path = RESULTS / "build_log.json"
    old = json.load(open(path)) if path.exists() and sys.argv[1:] else {}
    old.update(logs)
    json.dump({"split_seed": SPLIT_SEED, "segment_rules": segment.__doc__, **old} if "split_seed" not in old else old,
              open(path, "w"), indent=1, ensure_ascii=False)
