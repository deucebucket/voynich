"""Heidelberg UB (Bibliotheca Palatina) : fetch only the first ~70 KB of each METS file
(https://digi.ub.uni-heidelberg.de/diglitData/mets/<id>.xml, public, not disallowed by robots.txt) and keep MODS fields.
Cod. Pal. germ. 1..850 (cpg<N>) and Cod. Pal. lat. (cpl<N>) up to a cap. Resumable.
Usage: python3 scripts_library/dach_heidelberg.py cpg 1 850"""
import sys, json, pathlib, re, urllib.request, urllib.error, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library/_cache/dach/heidelberg"; C.mkdir(parents=True, exist_ok=True)
pre, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
def one(i):
    u = f"https://digi.ub.uni-heidelberg.de/diglitData/mets/{i}.xml"
    liblib._wait("digi.ub.uni-heidelberg.de")
    req = urllib.request.Request(u, headers={"User-Agent": liblib.UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            t = r.read(70000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return {"id": i, "status": e.code}
    except Exception as e:
        return {"id": i, "status": str(e)}
    if "Making sure you" in t[:2000]: raise liblib.Blocked("challenge")
    f = lambda p: re.findall(r"<mods:%s[^>]*>([^<]*)" % p, t)
    lic = re.findall(r'type="use and reproduction"[^>]*xlink:href="([^"]+)"', t)
    return {"id": i, "status": 200, "shelf": f("shelfLocator")[:1], "titles": [x for x in f("title")][:3], "dates": f("dateIssued"),
            "dateCreated": f("dateCreated"), "place": f("placeTerm")[:2], "lang": f("languageTerm")[:3], "extent": f("extent")[:3],
            "genre": f("genre")[:3], "topic": f("topic")[:5], "note": [x for x in f("note")][:6], "licence": lic[:1],
            "doi": [x for x in f("identifier") if x.startswith("10.")][:1]}
for n in range(lo, hi + 1):
    i = f"{pre}{n}"; f = C / f"{i}.json"
    if f.exists(): continue
    try: d = one(i)
    except liblib.Blocked as e: print("BLOCKED", e); break
    f.write_text(json.dumps(d, ensure_ascii=False))
    if n % 50 == 0: print(i, d.get("status"), flush=True)
