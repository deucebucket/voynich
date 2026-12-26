"""print group: BIU Sante / Numerabilis (Omeka S REST API, no robots.txt on host) fulltext queries for 15th-16th c. astro-medical books."""
import sys, json, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
CACHE = pathlib.Path(sys.argv[1]); (CACHE / "numer").mkdir(parents=True, exist_ok=True)
QS = ["sphaera", "kalendarium", "calendarium", "almanach", "ephemerides", "astrologia", "astronomia", "tacuinum", "hortus sanitatis", "herbarium", "prognosticatio", "algorismus", "arithmetica", "fasciculus medicinae", "iudicia astrologorum"]
def val(x, k):
    v = x.get(k)
    if isinstance(v, list) and v:
        return v[0].get("@value") or v[0].get("o:label") or ""
    return ""
out = {}
for q in QS:
    p = CACHE / "numer" / (liblib.slug(q) + ".json")
    if p.exists(): rows = json.loads(p.read_text())
    else:
        try:
            d = liblib.get_json("https://numerabilis.u-pariscite.fr/api/items?fulltext_search=" + q.replace(" ", "+") + "&per_page=40", timeout=120, retries=1)
        except Exception as e:
            print("ERR", q, e); continue
        rows = [{"api": x.get("@id"), "oid": x.get("o:id"), "ark": val(x, "dcterms:identifier"), "title": val(x, "dcterms:title"), "creator": val(x, "dcterms:creator"), "issued": val(x, "dcterms:issued"),
                 "publisher": val(x, "dcterms:publisher"), "format": val(x, "dcterms:format"), "owner": val(x, "bibo:owner"), "sudoc": val(x, "medica:identifiantSudoc")} for x in d]
        p.write_text(json.dumps(rows))
    for r in rows: out[r["oid"]] = r
    print(q, len(rows), flush=True)
(CACHE / "numer_all.json").write_text(json.dumps(list(out.values())))
