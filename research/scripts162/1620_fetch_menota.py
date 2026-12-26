#!/usr/bin/env python3
"""Round 162 (Proposal U): fetch the Menota main corpus (all 92 TEI-XML texts) and the Menota
entity list.  Network needed once; raw data is git-ignored (data162/raw/).

SOURCE   Medieval Nordic Text Archive (Menota), main catalogue
         https://clarino.uib.no/menota/catalogue/menota  ("Download all XML files" button).
         The button calls the Korpuskel API endpoint used below (read from the catalogue's
         public JavaScript bundle on 2026-11-26):
             https://clarino.uib.no/korpuskel-api/download-zip?corpus=menota
         Entity list (MUFI-compatible, referenced by every file's DOCTYPE):
             https://www.menota.org/menota-entities.txt
LICENCE  CC BY-SA 4.0 (every catalogue row and every file header we use states
         creativecommons.org/licenses/by-sa/4.0/; checked by 1622_build.py per file).
FETCHED  2026-11-26 (this round).  The zip is stored as-is with its sha256 in
         data162/raw/fetch_menota.json.

Rebuild:  python3 scripts162/1620_fetch_menota.py
"""
import hashlib, json, pathlib, time, urllib.request, zipfile

BASE = pathlib.Path(__file__).resolve().parent.parent
RAW = BASE / "data162" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
ZIP_URL = "https://clarino.uib.no/korpuskel-api/download-zip?corpus=menota"
ENT_URL = "https://www.menota.org/menota-entities.txt"


def get(url, path, timeout=300):
    req = urllib.request.Request(url, headers={"User-Agent": "voynich-research-round162 (statistics only)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest(), len(data)


def main():
    log = {"date": time.strftime("%Y-%m-%d"), "licence": "CC BY-SA 4.0", "files": {}}
    zp = RAW / "menota_all.zip"
    log["files"]["menota_all.zip"] = dict(zip(("sha256", "bytes"), get(ZIP_URL, zp)), url=ZIP_URL)
    ep = RAW / "menota-entities.txt"
    log["files"]["menota-entities.txt"] = dict(zip(("sha256", "bytes"), get(ENT_URL, ep)), url=ENT_URL)
    with zipfile.ZipFile(zp) as z:
        names = z.namelist()
        z.extractall(RAW / "menota")
    log["n_xml"] = len([n for n in names if n.endswith(".xml")])
    (RAW / "fetch_menota.json").write_text(json.dumps(log, indent=1))
    print(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
