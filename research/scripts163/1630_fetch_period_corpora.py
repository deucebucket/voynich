#!/usr/bin/env python3
"""Round 163 (Proposal V, Wave 5h): fetch the public period corpora used by scripts163/1631_proposal_v.py.

Raw files go to data163/raw/ (git-ignored; rebuild with `python3 scripts163/1630_fetch_period_corpora.py all`).
Nothing here is redistributed in git; only statistics derived from it are committed (results163/).
Fetched 2026-11-26.  Stdlib only.

| key      | resource                                    | URL                                                                                          | licence (as stated by the source)          |
|----------|---------------------------------------------|----------------------------------------------------------------------------------------------|--------------------------------------------|
| cantus   | CantusCorpus v1.0 (DACT; snapshot 2025-05-20) chants.csv + sources.csv | https://github.com/dact-chant/CantusCorpus/releases/tag/v1.0 (archival: http://hdl.handle.net/11234/1-6041) | CC BY-NC-SA 4.0 (cantuscorpus_1.0/README.md) |
| pceec2   | Parsed Corpus of Early English Correspondence 2 (Santorini 2022) parsed .psd + aif metadata | https://github.com/beatrice57/pceec2 (archive zip of main)                 | same as the 2006 OTA release (LICENSE.rst), research use |
| rem      | Referenzkorpus Mittelhochdeutsch v2.1 (1050-1350), TEI                | https://zenodo.org/record/13982324/files/ReM-v2.1_tei.zip                       | CC BY-SA 4.0                                |
| diakorp  | DIAKORP v5 (Czech National Corpus) via HistCorp, plain text with TEI header (dates) | https://zenodo.org/records/10013189/files/czech-diakorp-txt.zip          | CC BY-NC-SA 4.0                             |
| osta     | OSTA / HSMS Old Spanish Textual Archive, semi-paleographic transcriptions | https://github.com/hispanicseminary/OSTA (archive zip of main)                  | CC BY-NC-SA 4.0 (LICENSE.md)                |

Checked and NOT fetchable by a small legal script (see PREREG163): CMEPV bulk XML (quod.lib.umich.edu returns HTTP 403
to scripted clients, 2026-11-26), Digital Florentine Codex (Getty; no bulk-download licence stated), STB Old Czech
(search-only), GregoBase (optional, not used).
"""
import pathlib
import subprocess
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data163" / "raw"

SOURCES = {
    "cantus": [("https://github.com/dact-chant/CantusCorpus/releases/download/v1.0/sources.csv", "cantus/sources.csv"),
               ("https://github.com/dact-chant/CantusCorpus/releases/download/v1.0/chants.csv", "cantus/chants.csv")],
    "pceec2": [("https://github.com/beatrice57/pceec2/archive/refs/heads/main.zip", "pceec2/pceec2-main.zip")],
    "rem": [("https://zenodo.org/record/13982324/files/ReM-v2.1_tei.zip?download=1", "rem/ReM-v2.1_tei.zip")],
    "diakorp": [("https://zenodo.org/records/10013189/files/czech-diakorp-txt.zip?download=1", "diakorp/czech-diakorp-txt.zip")],
    "osta": [("https://github.com/hispanicseminary/OSTA/archive/refs/heads/main.zip", "osta/OSTA-main.zip")],
}


def fetch(key):
    for url, rel in SOURCES[key]:
        dst = RAW / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists() and dst.stat().st_size > 0:
            print("have", dst, dst.stat().st_size, flush=True)
        else:
            print("get", url, flush=True)
            subprocess.run(["curl", "-sSL", "--retry", "3", "-m", "1800", "-o", str(dst), url], check=True)
            print("  ->", dst, dst.stat().st_size, flush=True)
        if dst.suffix == ".zip":
            out = dst.parent / "x"
            if not out.exists():
                with zipfile.ZipFile(dst) as z:
                    z.extractall(out)
                print("  extracted ->", out, flush=True)


def main():
    keys = sys.argv[1:] or ["all"]
    if keys == ["all"]:
        keys = list(SOURCES)
    for k in keys:
        fetch(k)


if __name__ == "__main__":
    main()
