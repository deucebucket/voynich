"""Jordanus (Folkerts, Intl. Catalogue of Medieval Scientific MSS; PAL site ptolemaeus.badw.de, CC BY-SA 4.0):
official public search form (GET /jordanus/filter). Queries: (a) exact year in 'Date & place of origin' for
1340-1460, (b) century 14/15 x content keywords. Output data_library/finding_aids/jordanus_hits.jsonl (raw) and
rows merged by scripts_library/htr_60_rows.py. Resumable (cache)."""
import re, json, html, time, pathlib, urllib.parse, collections, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
BASE = liblib.BASE
OUT = BASE / "data_library/finding_aids"; OUT.mkdir(exist_ok=True, parents=True)
CACHE = BASE / "data_library/_cache/htr/jordanus"; CACHE.mkdir(parents=True, exist_ok=True)
HOST = "https://ptolemaeus.badw.de/jordanus/filter?"
KW = ["astrolog", "astronom", "horoscop", "planet", "almanac", "kalend", "calend", "computus", "tabul", "ephemer", "algorism", "algorit", "numer", "abac", "sphaer", "sphere", "zodiac", "iupiter", "jupiter", "saturn", "flebot", "minutio", "volvel", "astrolab", "prognost", "alfons", "arithm", "cosmogr", "eclips", "conjunction", "tables"]
def q(params):
    key = urllib.parse.urlencode(params)
    c = CACHE / (re.sub(r"\W+", "_", key) + ".html")
    if c.exists(): return c.read_text(encoding="utf-8")
    t = liblib.get(HOST + key); c.write_text(t, encoding="utf-8"); return t
ROW = re.compile(r'<tr class="[^"]*" role="row">\s*<td>(.*?)<a class="dark key" href="/jordanus/ms/(\d+)[^"]*">MS</a></td>\s*<td>(.*?)</td>\s*<td class="mark">(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>', re.S)
def parse(t, tag):
    out = []
    for m in ROW.finditer(t):
        g = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in m.groups()]
        out.append(dict(ms=g[1], shelfmark=g[0], field=g[2], value=g[3], persons=g[4], titles=g[5], incipits=g[6][:400], query=tag))
    return out
rows = []
for y in range(1340, 1461):
    rows += parse(q({"7.00": str(y)}), f"date={y}")
for c in ("14", "15"):
    for k in KW:
        rows += parse(q({"6.00": c, "4.00": k}), f"cent={c}&contents~{k}")
        rows += parse(q({"6.00": c, "3.00": k}), f"cent={c}&title~{k}")
with open(OUT / "jordanus_hits.jsonl", "w", encoding="utf-8") as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows), "hit rows", len({r['ms'] for r in rows}), "distinct MSS")
