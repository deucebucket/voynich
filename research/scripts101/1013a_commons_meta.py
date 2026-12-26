#!/usr/bin/env python3
"""Round 101: fetch Wikimedia Commons file metadata (licence, date, description, source, size, url) for a list
of File: titles (one per line).  Usage: python3 -I 1013a_commons_meta.py <titles.txt> <out.json>"""
import sys, json, time, urllib.parse, urllib.request
UA = {"User-Agent": "research-symbol-library/1.0 (low volume)"}
titles = [t.strip() for t in open(sys.argv[1]) if t.strip().startswith("File:")]
out = {}
for i in range(0, len(titles), 40):
    chunk = titles[i:i + 40]
    q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo|categories", "cllimit": "max",
                                "iiprop": "url|size|extmetadata|sha1", "titles": "|".join(chunk)})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers=UA), timeout=60) as r:
                d = json.load(r)
            break
        except Exception as ex:
            time.sleep(5 * (attempt + 1))
    for p in d["query"]["pages"].values():
        ii = (p.get("imageinfo") or [{}])[0]
        em = {k: v.get("value") for k, v in (ii.get("extmetadata") or {}).items()}
        out[p["title"]] = {"url": ii.get("url"), "descriptionurl": ii.get("descriptionurl"), "width": ii.get("width"),
                           "height": ii.get("height"), "sha1": ii.get("sha1"), "categories": [c["title"] for c in p.get("categories", [])],
                           "meta": {k: em.get(k) for k in ["ImageDescription", "DateTimeOriginal", "LicenseShortName", "License",
                                                           "UsageTerms", "Artist", "Credit", "ObjectName", "Restrictions", "Copyrighted"]}}
    time.sleep(1)
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print(len(out))
