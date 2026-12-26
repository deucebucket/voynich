#!/usr/bin/env python3
"""Merge data_library/_parts/*.csv (one per harvest group) into data_library/catalog.csv.

- header = liblib.CATALOG_FIELDS plus: group, tag_basis, priority
- dedup on (institution, shelfmark, title) keeping the row with a manifest / more fields
- priority: A = pre1450 + manifest + astronomical/calendar/horoscope/account/notarial/merchant genre
            B = other pre1450 with a need tag; C = early / reference / no manifest
- tag_basis: 'keyword' means the need tag came from catalogue-text keywords, not from an image check.
Also writes data_library/catalog_summary.md (counts per genre / need / period / group).
"""
import csv, pathlib, re, sys
from collections import Counter
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib as L

P = L.BASE / "data_library" / "_parts"
FIELDS = L.CATALOG_FIELDS + ["group", "tag_basis", "priority", "genre_class"]
GC = [("printed", r"printed|incunab|ref_printed"), ("reference work", r"scholarly|reference work|plates"),
      ("astronomical tables", r"astronom|ephemer|planetary|jordanus|ptolemaic|mathematic|computus|compotus|compot|algorism|arithmetic|table"),
      ("almanac/calendar", r"almanac|calendar|kalend"),
      ("astrological/medical astrology", r"astrolog|horoscop|nativit|zodiac|bloodlet|phlebot|prognostic|medicine"),
      ("herbal", r"herbal|botan|plant"), ("recipe", r"recipe|receipt|cookery|alchem"),
      ("inventory", r"inventor|probate|guardianship|dowry|pharmacopeia"),
      ("accounts/merchant", r"account|ledger|merchant|compotus rolls|compot|tariff|customs|commerc|letters"),
      ("charters/seals", r"charter|seal|deed|notarial|court roll|rental|register|document"),
      ("verse", r"verse|poetry|poem|carmina|hymn|ballad|lyric"),
      ("cipher/secret writing", r"cipher|cryptogr|secret"),
      ("non-Latin", r"arab|hebrew|greek|syriac|armen|slavon|persian|georgian|coptic|chinese|sanskrit|ethiop")]
def genre_class(r):
    g = (r.get("genre", "") + " " + r.get("title", "") + " " + r.get("needs", "")).lower()
    for name, rx in GC:
        if re.search(rx, g):
            return name
    return "other/unclassified"

HOT = re.compile(r"astronom|astrolog|calendar|almanac|horoscop|nativit|computus|compot|table|account|ledger|notar|merchant|letter|seal|bloodlet|zodiac|volvelle|ephemer|inventor|register", re.I)

rows, seen = [], {}
for f in sorted(P.glob("*.csv")):
    if f.name in ("print_citations.csv",):
        continue
    grp = f.stem.split("_overflow")[0]
    for r in csv.DictReader(open(f, encoding="utf-8")):
        if not r.get("id"):
            continue
        r["group"] = grp
        r["tag_basis"] = "finding_aid" if "finding_aid" in r.get("needs", "") else "keyword"
        key = (r.get("institution", "").strip().lower(), r.get("shelfmark", "").strip().lower(), r.get("title", "").strip().lower()[:80])
        if key in seen:
            old = rows[seen[key]]
            if (not old.get("iiif_manifest") and r.get("iiif_manifest")):
                rows[seen[key]] = r
            continue
        seen[key] = len(rows)
        rows.append(r)

ids = Counter(r["id"] for r in rows)
for r in rows:
    if ids[r["id"]] > 1:  # disambiguate id collisions across groups
        r["id"] = f"{r['group']}-{r['id']}" if not r["id"].startswith(r["group"]) else r["id"] + "x"
for r in rows:
    per, g = r.get("period", ""), r.get("genre", "") + " " + r.get("title", "")
    if per == "pre1450" and r.get("iiif_manifest") and HOT.search(g) and r.get("needs"):
        r["priority"] = "A"
    elif per == "pre1450" and r.get("needs"):
        r["priority"] = "B"
    else:
        r["priority"] = "C"

# --- robots.txt audit of every manifest host: rows on disallowed hosts become browser-only
import urllib.parse, json
hosts = {}
for r in rows:
    u = r.get("iiif_manifest", "")
    if u.startswith("http"):
        h = urllib.parse.urlparse(u).netloc
        hosts.setdefault(h, u)
dis = {h for h, u in hosts.items() if not L.robots_ok(u)}
purged = 0
for r in rows:
    u = r.get("iiif_manifest", "")
    if u.startswith("http") and urllib.parse.urlparse(u).netloc in dis:
        r["access_method"] = "browser-only (host robots.txt disallows scripted fetch)"
        if r.get("fetched") == "y":
            m = L.BASE / "data_library" / "manifests" / f"{r['id']}.json"
            if m.exists(): m.unlink(); purged += 1
        r["fetched"] = "n"
        r["notes"] = (r.get("notes", "") + " | robots-disallowed host: view in a browser").strip(" |")
print("robots-disallowed manifest hosts:", sorted(dis), "purged", purged)
(L.BASE / "data_library" / "robots_disallowed_hosts.txt").write_text("\n".join(sorted(dis)) + "\n")

# --- d_rum is only a candidate tag unless the shelfmark has a verified exemplar
ex = set()
exf = L.BASE / "data156" / "exemplars" / "manifest.csv"
if exf.exists():
    for e in csv.DictReader(open(exf, encoding="utf-8")):
        if e["lineage"] == "d_rum_rotunda" and e["verified"] == "yes":
            ex.add(e["shelfmark"].strip().lower())
for r in rows:
    tags = [t.strip() for t in r.get("needs", "").split(",") if t.strip()]
    if "d_rum" in tags and r.get("shelfmark", "").strip().lower() not in ex:
        tags = ["d_rum_cand" if t == "d_rum" else t for t in tags]
        r["needs"] = ",".join(tags)

for r in rows:
    r["genre_class"] = genre_class(r)
out = L.BASE / "data_library" / "catalog.csv"
L.write_rows(out, rows, FIELDS)
S = ["# Catalog summary (generated by scripts_library/merge_catalog.py)", "", f"Rows: {len(rows)}", ""]
def table(title, ctr):
    S.extend([f"## {title}", "", "| value | rows |", "|---|---|"] + [f"| {k or '(blank)'} | {v} |" for k, v in ctr.most_common()] + [""])
table("By group", Counter(r["group"] for r in rows))
table("By period", Counter(r.get("period", "") for r in rows))
table("By priority", Counter(r["priority"] for r in rows))
table("By genre class (regex over genre/title/needs; first match wins)", Counter(r["genre_class"] for r in rows))
nc = Counter()
for r in rows:
    for n in r.get("needs", "").split(","):
        if n.strip(): nc[n.strip()] += 1
table("By need tag (a row may carry several; keyword-derived unless finding_aid)", nc)
table("With IIIF manifest", Counter("yes" if r.get("iiif_manifest") else "no" for r in rows))
table("Stored manifests / texts (fetched=y)", Counter(r.get("fetched", "") for r in rows))
(L.BASE / "data_library" / "catalog_summary.md").write_text("\n".join(S))
print(len(rows), "rows ->", out)
