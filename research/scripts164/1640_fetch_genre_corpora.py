#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 164 (Proposal W, Wave 5i): fetch the public pre-1450 genre corpora used by scripts164/1641_proposal_w.py.

Raw files go to data164/raw/ (git-ignored; rebuild with `python3 scripts164/1640_fetch_genre_corpora.py all`).
Nothing is redistributed in git; only statistics derived from it are committed (results164/).
Fetched 2026-11-26.  Stdlib + curl.

| key        | genre       | resource                                                          | URL                                                                                 | licence (as stated by the source) |
|------------|-------------|-------------------------------------------------------------------|-------------------------------------------------------------------------------------|-----------------------------------|
| foc        | instruction | The Forme of Cury (c. 1390), Pegge 1780 ed., Project Gutenberg #8102 | https://gutenberg.pglaf.org/cache/epub/8102/pg8102.txt (PG mirror; www.gutenberg.org answered 503 to scripts) | Project Gutenberg License (public-domain text) |
| mog        | instruction | The Master of Game (1406-1413), Baillie-Grohman 1909, PG #43452     | https://gutenberg.pglaf.org/cache/epub/43452/pg43452.txt                             | Project Gutenberg License |
| cennini    | instruction | Cennino Cennini, Il libro dell'arte (c. 1390s), Milanesi 1859, it.wikisource | https://it.wikisource.org/wiki/Il_libro_dell%27arte (MediaWiki API action=parse, one page per chapter) | public-domain source text; Wikisource contributions CC BY-SA 4.0 |
| mandeville | travel      | The Travels of Sir John Mandeville (Cotton version, modern spelling, Macmillan 1900), PG #782 | https://gutenberg.pglaf.org/cache/epub/782/pg782.txt | Project Gutenberg License |
| milione    | travel      | Marco Polo, Il Milione (Tuscan version), ed. D. Olivieri, Laterza 1912, it.wikisource (Addendum A: the Pagani 1827 Crusca transcription has only 30 of its chapters on Wikisource) | https://it.wikisource.org/wiki/Il_milione_(Laterza,_1912) | public-domain source text; Wikisource CC BY-SA 4.0 |
| hildegard  | women's med | Hildegard of Bingen, Causae et curae, Kaiser (Teubner 1903), Internet Archive OCR | https://archive.org/download/hildegardiscaus00hildgoog/hildegardiscaus00hildgoog_djvu.txt | public-domain edition (1903) |

Checked and NOT used (see PREREG164): Biblioteca Italiana bibit001396 / bibit000785 (JavaScript application, licence
'Unknown', modern in-copyright editions); IA OCR of Velluti 1914 / Pitti 1905 (editorial footnotes interleaved, entry
boundaries not recoverable); ancientlibrary.net Trotula (text of Green's in-copyright critical edition via Mirabile);
Curious Cures / CUDL (no bulk export; terms forbid systematic extraction); digilibLT Caelius gynaecia (about 16 KB,
below the size gate; CC BY-NC-SA 3.0); MarVels Ca' Foscari EVT editions (no bulk text endpoint located).
"""
import html
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data164" / "raw"
UA = "VoynichResearchBot/0.1 (statistical research round 164) curl"

FILES = {
    "foc": ("https://gutenberg.pglaf.org/cache/epub/8102/pg8102.txt", "foc_pg8102.txt"),
    "mog": ("https://gutenberg.pglaf.org/cache/epub/43452/pg43452.txt", "mog_pg43452.txt"),
    "mandeville": ("https://gutenberg.pglaf.org/cache/epub/782/pg782.txt", "mandeville_pg782.txt"),
    "hildegard": ("https://archive.org/download/hildegardiscaus00hildgoog/hildegardiscaus00hildgoog_djvu.txt",
                  "hildegard_kaiser1903_djvu.txt"),
}
WIKI = {
    "cennini": ("Il libro dell'arte/", "cennini_wikisource.json"),
    "milione": ("Il milione (Laterza, 1912)/", "milione_wikisource.json"),
}
API = "https://it.wikisource.org/w/api.php"


def curl(url, dst=None):
    cmd = ["curl", "-sSL", "--retry", "3", "-m", "300", "-A", UA, url]
    if dst:
        subprocess.run(cmd + ["-o", str(dst)], check=True)
        return None
    return subprocess.run(cmd, check=True, capture_output=True).stdout.decode("utf-8")


def api(**kw):
    kw["format"] = "json"
    for k in range(6):
        try:
            return json.loads(curl(API + "?" + urllib.parse.urlencode(kw)))
        except (json.JSONDecodeError, subprocess.CalledProcessError):
            time.sleep(10 * (k + 1))
    raise RuntimeError("wikisource API failed: %r" % kw)


def html_text(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S)
    h = re.sub(r'<span[^>]*class="[^"]*(pagenumber|numeropagina|ws-pagenum|reference)[^"]*"[^>]*>.*?</span>', " ", h, flags=re.S)
    h = re.sub(r"<sup[^>]*>.*?</sup>", " ", h, flags=re.S)
    h = re.sub(r'<div[^>]*class="[^"]*(references|noprint|ws-noexport)[^"]*"[^>]*>.*?</div>', " ", h, flags=re.S)
    h = re.sub(r"</p>|<br\s*/?>|</h\d>|</div>", "\n\n", h)
    return html.unescape(re.sub(r"<[^>]+>", " ", h))


def fetch_wiki(key):
    """Addendum A: it.wikisource rate-limits per-page action=parse, and chapter pages only transclude scan pages
    (<pages index=... from=... to=... section=...>).  So: list the chapter pages (allpages), read their wikitext and
    then the transcluded 'Pagina:' pages in batches of 50 titles (prop=revisions), one request every 2 s, maxlag=5."""
    prefix, fn = WIKI[key]
    dst = RAW / fn
    if dst.exists():
        print("have", dst)
        return
    titles, cont = [], {}
    while True:
        r = api(action="query", list="allpages", apprefix=prefix, apnamespace=0, aplimit="max", **cont)
        titles += [p["title"] for p in r["query"]["allpages"]]
        if "continue" not in r:
            break
        cont = {"apcontinue": r["continue"]["apcontinue"]}

    def contents(ts):
        out = {}
        for i in range(0, len(ts), 50):
            r = api(action="query", titles="|".join(ts[i:i + 50]), prop="revisions", rvprop="content", rvslots="main",
                    maxlag=5)
            for pg in r["query"]["pages"].values():
                if "revisions" in pg:
                    out[pg["title"]] = pg["revisions"][0]["slots"]["main"]["*"]
            time.sleep(2)
        return out
    chap = contents(titles)
    need = set()
    for wt in chap.values():
        for m in re.finditer(r'<pages\s+index="([^"]+)"\s+from=(\d+)\s+to=(\d+)', wt):
            for n in range(int(m.group(2)), int(m.group(3)) + 1):
                need.add(f"Pagina:{m.group(1)}/{n}")
    pages = contents(sorted(need))
    dst.write_text(json.dumps({"source": API, "fetched": time.strftime("%Y-%m-%d"), "prefix": prefix,
                               "chapters": chap, "scan_pages": pages}, ensure_ascii=False))
    print("  ->", dst, len(chap), "chapter pages,", len(pages), "scan pages", flush=True)


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    keys = sys.argv[1:] or ["all"]
    if keys == ["all"]:
        keys = list(FILES) + list(WIKI)
    for k in keys:
        if k in FILES:
            url, fn = FILES[k]
            dst = RAW / fn
            if not dst.exists() or dst.stat().st_size == 0:
                print("get", url, flush=True)
                curl(url, dst)
            print("have", dst, dst.stat().st_size)
        else:
            fetch_wiki(k)


if __name__ == "__main__":
    main()
