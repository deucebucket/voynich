import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)
import json, collections, re, sys
sys.path.insert(0,str(code_root() / "scripts"))
from vstats import bigram_conditional_entropy as H2f, near_duplicate_rate
import strip71 as s
B=str(main_root())
rows=[json.loads(l) for l in open(B+"/data/eva_words.jsonl")]
print("rows",len(rows), collections.Counter(r.get("space_after") for r in rows))
bad=[r for r in rows if not re.fullmatch(r"[a-z]+",(r.get("word") or "").strip().lower())]
print("skipped tokens (non a-z):",len(bad), [r["word"] for r in bad[:15]])
print("line_type", collections.Counter(r.get("line_type") for r in rows).most_common(8))
MULTI=["cth","ckh","tch","pch","fch","dch","sch","ch","sh","qo"]
def tok(w):
    g=[];i=0
    while i<len(w):
        for m in MULTI:
            if w.startswith(m,i): g.append(m); i+=len(m); break
        else: g.append(w[i]); i+=1
    return tuple(g)
def build(join_uncertain):
    words=[];pages=[];pend=None
    for r in rows:
        w=(r.get("word") or "").strip().lower()
        if not re.fullmatch(r"[a-z]+",w): pend=None; continue
        if pend is not None and pend[1]==r["line_id"]:
            words[-1]=words[-1]+w
        else:
            words.append(w); pages.append(r["page_id"])
        pend=(w,r["line_id"]) if (join_uncertain and r.get("space_after")=="uncertain") else None
    breaks=[i for i in range(1,len(words)) if pages[i]!=pages[i-1]]
    return words,breaks
for ju in (False,True):
    words,breaks=build(ju)
    u=[tok(w) for w in words]
    m=s.stream_metrics(u,breaks)
    print("join uncertain spaces" if ju else "as published", m)
