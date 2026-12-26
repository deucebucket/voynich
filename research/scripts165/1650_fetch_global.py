#!/usr/bin/env python3
"""Round 165 (Proposal X, Wave 5j): fetch the three new pre-1450 non-Latin technical / medical texts used by
scripts165/1651_proposal_x.py.  Every other corpus of the round is an existing round-15 corpus (data15/corpora/,
rebuild: `python3 scripts15/150_fetch.py && python3 scripts15/151_build.py`).

Raw files go to data165/raw/ (git-ignored; rebuild with `python3 scripts165/1650_fetch_global.py`).
Nothing here is redistributed in git; only statistics derived from it are committed (results165/).
Fetched 2026-11-26.  Stdlib + curl only.  A fetch log with bytes and sha256 is written to data165/raw/fetch_log.json.

| key       | text (composition date)                                   | URL                                                                                                   | licence (as stated by the source)                        |
|-----------|-----------------------------------------------------------|-------------------------------------------------------------------------------------------------------|----------------------------------------------------------|
| qanun     | Ibn Sina, al-Qanun fi al-tibb (author d. 428 AH / 1037 CE) | OpenITI GitHub repo 0450AH, file 0428IbnSina.QanunFiTibb.Shamela0010706-ara1.completed                 | OpenITI corpus CC BY-NC-SA 4.0 (Zenodo 10.5281/zenodo.17767721; Prompt28 verified live) |
| dioscorides | Dioscorides, De materia medica (1st c. CE)              | First1KGreek data/tlg0656/tlg001/tlg0656.tlg001.1st1K-grc1.xml                                        | CC BY-SA 4.0 (GitHub repo licence, read via API 2026-11-26) |
| caraka    | Caraka-samhita (composed before c. 2nd-4th c. CE redaction) | SARIT-corpus carakasamhita.xml (IAST, TEI)                                                          | CC BY-SA 3.0 Unported (TEI header <availability>)          |

Checked and NOT used (see PREREG165): CText (scraping prohibited by ToS), TITUS (republication by permission only),
TLG (paywalled), Kanripo (licence only on secondary sources), GRETIL legacy Caraka file ("reference purposes only"),
Beta masaheft / TraCES (catalogue data; TraCES licence not stated), Digilib / Arak29 / Calfa (no bulk route).
"""
import hashlib
import json
import pathlib
import subprocess
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data165" / "raw"

SOURCES = {
    "qanun": ("https://raw.githubusercontent.com/OpenITI/0450AH/master/data/0428IbnSina/0428IbnSina.QanunFiTibb/"
              "0428IbnSina.QanunFiTibb.Shamela0010706-ara1.completed", "qanun/0428IbnSina.QanunFiTibb.Shamela0010706-ara1.completed",
              "CC BY-NC-SA 4.0 (OpenITI)"),
    "dioscorides": ("https://raw.githubusercontent.com/OpenGreekAndLatin/First1KGreek/master/data/tlg0656/tlg001/"
                    "tlg0656.tlg001.1st1K-grc1.xml", "dioscorides/tlg0656.tlg001.1st1K-grc1.xml", "CC BY-SA 4.0 (First1KGreek)"),
    "caraka": ("https://raw.githubusercontent.com/sarit/SARIT-corpus/master/carakasamhita.xml", "caraka/carakasamhita.xml",
               "CC BY-SA 3.0 Unported (SARIT TEI header)"),
}


def main():
    log = {}
    for key, (url, rel, lic) in SOURCES.items():
        dst = RAW / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not (dst.exists() and dst.stat().st_size > 0):
            print("get", url, flush=True)
            subprocess.run(["curl", "-sSL", "--retry", "3", "-m", "600", "-o", str(dst), url], check=True)
        b = dst.read_bytes()
        log[key] = {"url": url, "file": rel, "licence": lic, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
                    "fetched": time.strftime("%Y-%m-%d")}
        print(key, len(b), flush=True)
    (RAW / "fetch_log.json").write_text(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
