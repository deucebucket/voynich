#!/usr/bin/env python3
"""Round 10: fetch raw control texts into data10/raw/<source>/ (skips files already present).

Sources
  latinlibrary_caesar/gall{1..8}.shtml   https://www.thelatinlibrary.com/caesar/gallN.shtml
                                         Caesar, De Bello Gallico, LATIN (book 8 is Hirtius).
  wikisource_decameron/*.html            it.wikisource.org rendered pages (action=render) of
                                         Boccaccio, Decameron (ed. Massera, Laterza 1927):
                                         Proemio, Giornata prima and seconda.
Bede and Dante raw files are the round-1 downloads in data/ (read-only here).
NOTE: Gutenberg #3726 ("The Decameron") is Rigg's ENGLISH translation and must not be used.
Requests carry a generic User-Agent and nothing else. Files are data only.
"""
import pathlib, time, urllib.request, urllib.parse

BASE = pathlib.Path(__file__).resolve().parent.parent
RAW = BASE / "data10" / "raw"
UA = "Mozilla/5.0 (compatible; research-corpus-fetch/1.0)"

ORD = ["prima", "seconda", "terza", "quarta", "quinta", "sesta", "settima", "ottava", "nona", "decima"]
DECAMERON_PAGES = ["Decameron/Proemio"]
for day in ["prima", "seconda"]:
    DECAMERON_PAGES.append(f"Decameron/Giornata {day}/Introduzione")
    DECAMERON_PAGES += [f"Decameron/Giornata {day}/Novella {o}" for o in ORD]
    DECAMERON_PAGES.append(f"Decameron/Giornata {day}/Conclusione")

def fetch(url, dest):
    if dest.exists() and dest.stat().st_size > 1000:
        return "cached"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            dest.write_bytes(data)
            time.sleep(1.0)
            return f"fetched {len(data)} bytes"
        except Exception as e:  # polite backoff
            err = e
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"failed {url}: {err}")

def main():
    d = RAW / "latinlibrary_caesar"; d.mkdir(parents=True, exist_ok=True)
    for i in range(1, 9):
        print(f"caesar gall{i}:", fetch(f"https://www.thelatinlibrary.com/caesar/gall{i}.shtml", d / f"gall{i}.shtml"))
    d = RAW / "wikisource_decameron"; d.mkdir(parents=True, exist_ok=True)
    for k, title in enumerate(DECAMERON_PAGES):
        name = f"{k:02d}_" + title.split("Decameron/")[1].replace("/", "__").replace(" ", "_") + ".html"
        url = "https://it.wikisource.org/w/index.php?" + urllib.parse.urlencode({"title": title.replace(" ", "_"), "action": "render"})
        print(f"decameron {title}:", fetch(url, d / name))

if __name__ == "__main__":
    main()
