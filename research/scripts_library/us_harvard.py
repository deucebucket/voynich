"""us group: Harvard LibraryCloud (official public API, no key) harvester for medieval manuscripts.
Caches raw MODS records in data_library/_cache/us_harvard.jsonl (dedup by recordIdentifier)."""
import json, sys, pathlib, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib

API = "https://api.lib.harvard.edu/v2/items.json?"
OUT = liblib.BASE / "data_library" / "_cache" / "us_harvard.jsonl"
OUT.parent.mkdir(parents=True, exist_ok=True)

QUERIES = [
    dict(genre="Manuscripts, Medieval"),
    dict(genre="Manuscripts, Renaissance"),
    dict(genre="Manuscripts, Latin (Medieval and modern)"),
    dict(genre="Manuscripts, Medieval", q="astrolog OR calendar OR almanac OR computus OR zodiac OR bloodletting"),
    dict(q="manuscript 14th century", repository="Houghton"),
    dict(q="manuscript 15th century", repository="Houghton"),
    dict(q="astrological manuscript", repository="Houghton"),
    dict(q="calendar manuscript 1400", repository="Houghton"),
    dict(q="medical manuscript 14th century", repository="Houghton"),
    dict(q="medical manuscript 15th century"),
    dict(q="herbal manuscript"),
    dict(q="recipes manuscript 15th century"),
    dict(q="accounts manuscript 14th century"),
    dict(q="notarial manuscript"),
    dict(q="computus manuscript"),
    dict(q="almanac manuscript 15th century"),
    dict(q="astronomical tables manuscript"),
    dict(q="bloodletting manuscript"),
    dict(q="merchant account book manuscript 15th century"),
    dict(q="Manuscripts, Medieval", repository="Countway Medicine"),
    dict(q="Manuscripts, Medieval", repository="History of Science"),
    dict(q="Manuscripts, Medieval", repository="Widener"),
    dict(q="Manuscripts, Medieval", repository="Law School"),
    dict(q="Manuscripts, Medieval", repository="Medieval Studies Lib"),
]


def main():
    seen = {}
    if OUT.exists():
        for l in open(OUT):
            r = json.loads(l)
            seen[r["rid"]] = r
    with open(OUT, "a") as f:
        for q in QUERIES:
            start = 0
            while True:
                p = dict(q, limit=250, start=start)
                try:
                    d = liblib.get_json(API + urllib.parse.urlencode(p))
                except Exception as e:
                    print("ERR", q, e)
                    break
                n = d["pagination"]["numFound"]
                mods = (d.get("items") or {}).get("mods") or []
                if isinstance(mods, dict):
                    mods = [mods]
                new = 0
                for m in mods:
                    ri = m.get("recordInfo", {}).get("recordIdentifier")
                    if isinstance(ri, list):
                        ri = ri[0]
                    rid = ri.get("#text") if isinstance(ri, dict) else str(ri)
                    if rid in seen:
                        continue
                    seen[rid] = {"rid": rid, "mods": m}
                    f.write(json.dumps(seen[rid]) + "\n")
                    new += 1
                print(q, start, n, "new", new, flush=True)
                start += 250
                if start >= min(n, 4000) or not mods:
                    break


if __name__ == "__main__":
    main()
