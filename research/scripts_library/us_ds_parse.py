"""us group: parse the Digital Scriptorium open data export (ds-exports/json, CC BY 4.0, Wikibase JSON dump)
into data_library/_cache/us_ds_records.jsonl (one dict per DS catalogue record)."""
import gzip, json, pathlib, sys, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library" / "_cache" / "ds"
d = json.load(gzip.open(C / "ds.json.gz"))
byid = {x["id"]: x for x in d}
lab = lambda q: byid.get(q, {}).get("labels", {}).get("en", {}).get("value", q)


def vals(it, p):
    out = []
    for s in it.get("claims", {}).get(p, []) if isinstance(it.get("claims"), dict) else []:
        dv = s["mainsnak"].get("datavalue")
        if not dv:
            continue
        v = dv["value"]
        if isinstance(v, dict) and "id" in v:
            v = lab(v["id"])
        elif isinstance(v, dict) and "time" in v:
            v = v["time"]
        out.append(v)
    return out


n = 0
with open(C.parent / "us_ds_records.jsonl", "w") as f:
    for it in d:
        if it["type"] != "item" or not isinstance(it.get("claims"), dict) or "P3" not in it["claims"]:
            continue
        r = {"qid": it["id"], "label": it["labels"].get("en", {}).get("value", ""),
             "desc": it.get("descriptions", {}).get("en", {}).get("value", "")}
        for k, p in dict(dsid="P1", title="P10", genre="P18", subject="P19", lang="P21", dateasrec="P23", century="P24", dated="P26",
                         place="P27", placeauth="P28", phys="P29", note="P32", latest="P36", earliest="P37", start="P38", end="P39",
                         inst="P4", instrec="P5", shelf="P8", link="P9", iiif="P41", extid="P40", wd="P42", material="P30", instid="P7").items():
            r[k] = vals(it, p)
        f.write(json.dumps(r) + "\n")
        n += 1
print(n)
