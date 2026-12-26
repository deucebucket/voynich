#!/usr/bin/env python3
"""Round 38: fetch Celsus, De medicina books 1-8 (Latin, Marx 1915, LacusCurtius transcription,
public domain) into data38/raw/celsus_<book>.html.  The only script of the round that uses the
network; everything else reads data38/."""
import pathlib
import urllib.request

BASE = pathlib.Path(__file__).resolve().parent.parent
RAW = BASE / "data38" / "raw"
URL = "https://penelope.uchicago.edu/Thayer/L/Roman/Texts/Celsus/{b}*.html"


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for b in range(1, 9):
        req = urllib.request.Request(URL.format(b=b), headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=60).read()
        (RAW / f"celsus_{b}.html").write_bytes(data)
        print(b, len(data))


if __name__ == "__main__":
    main()
