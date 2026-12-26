#!/usr/bin/env python3
"""Round 162 (Proposal U): fetch the Aberdeen Bestiary (Aberdeen University Library MS 24,
England c. 1200) line-preserving Latin transcription, one HTML page per folio side.

SOURCE   https://www.abdn.ac.uk/bestiary/ms24/<folio>  (folio list read from
         https://www.abdn.ac.uk/bestiary/ms24).  Each page has a <div class="transcription">
         whose text marks every manuscript line end with a backslash "\\" (words broken across
         lines appear as "hester\\num").  Fetched 2026-11-26.
LICENCE  (c) University of Aberdeen; publicly readable web transcription
         (policies: https://www.abdn.ac.uk/collections/about/policies/).  No open licence:
         the raw HTML is git-ignored, NOT redistributed, and only aggregate statistics are
         published.  1 request per second.

Rebuild:  python3 scripts162/1621_fetch_aberdeen.py
"""
import hashlib, json, pathlib, re, time, urllib.request

BASE = pathlib.Path(__file__).resolve().parent.parent
RAW = BASE / "data162" / "raw" / "aberdeen"
RAW.mkdir(parents=True, exist_ok=True)
ROOT = "https://www.abdn.ac.uk/bestiary/ms24"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "voynich-research-round162 (statistics only)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    idx = get(ROOT).decode("utf-8", "replace")
    (RAW / "_index.html").write_text(idx)
    fols = []
    for f in re.findall(r"ms24/(f\d+[rv])", idx):
        if f not in fols:
            fols.append(f)
    log = {"date": time.strftime("%Y-%m-%d"), "root": ROOT, "n_folios": len(fols), "files": {}}
    for f in fols:
        p = RAW / f"{f}.html"
        if not p.exists():
            data = get(f"{ROOT}/{f}")
            p.write_bytes(data)
            time.sleep(1.0)
        log["files"][f] = hashlib.sha256(p.read_bytes()).hexdigest()
    (RAW / "fetch_aberdeen.json").write_text(json.dumps(log, indent=1))
    print(len(fols), "folio pages")


if __name__ == "__main__":
    main()
