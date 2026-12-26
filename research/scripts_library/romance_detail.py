"""G=romance stage 2: fetch Biblissima manifest detail page per candidate (title, description, rights).
Resumable; cache in data_library/_cache/romance/d_<pid>.html. Output cache/detail.json."""
import sys, re, json, html, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
CACHE = liblib.BASE / "data_library/_cache/romance"
PORTAL = "https://iiif.biblissima.fr/collections/manifest/"


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def parse(t):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    i = t.find("</header>")
    body = t[i:]
    d = {}
    for k, v in re.findall(r"<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>", body, re.S):
        d.setdefault(clean(k), clean(v))
    if not d:
        txt = clean(body)
        for key in ("Title", "Description", "Rights", "Date", "Language"):
            m = re.search(key + r" (.{0,1500}?)(?= (?:Agent|Description|Rights|Source|Library|Shelfmark|Language|Date|Title|Physical|Custodial)\b|$)", txt)
            if m:
                d[key] = m.group(1)
    return d, clean(body)[:3000]


def main():
    cand = json.load(open(CACHE / "cand.json"))["cand"]
    out = {}
    for n, (pid, c) in enumerate(cand.items()):
        f = CACHE / f"d_{pid}.html"
        try:
            if f.exists():
                t = f.read_text(encoding="utf-8")
            else:
                t = liblib.get(PORTAL + pid)
                f.write_text(t, encoding="utf-8")
        except Exception as e:
            out[pid] = {"error": str(e)}
            continue
        d, raw = parse(t)
        out[pid] = {"fields": d, "raw": raw}
        if n % 25 == 0:
            print(n, len(cand), flush=True)
    (CACHE / "detail.json").write_text(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
