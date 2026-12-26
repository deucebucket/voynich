#!/usr/bin/env python3
"""Round 62: fetch the positive-control text (prereg scripts62/PREREG62_DENOMINATIONS.md).

Culpeper, Pharmacopoeia Londinensis, or The London Dispensatory (London 1653),
EEBO-TCP Phase 1 transcription A35381 (public domain / CC0), from the TCP GitHub mirror.
Also fetches A47264 (Countess of Kent, A Choice Manual, 1653), looked at and not used
(units written as words almost everywhere, see prereg). Writes data62/raw/.
"""
import pathlib, urllib.request, hashlib, json

BASE = pathlib.Path(__file__).resolve().parent.parent
RAW = BASE / "data62" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
URL = "https://raw.githubusercontent.com/textcreationpartnership/{0}/master/{0}.xml"
info = {}
for tcp in ("A35381", "A47264"):
    p = RAW / f"{tcp}.xml"
    if not p.exists():
        urllib.request.urlretrieve(URL.format(tcp), p)
    info[tcp] = {"url": URL.format(tcp), "bytes": p.stat().st_size,
                 "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
json.dump(info, open(RAW / "fetch_log.json", "w"), indent=1)
print(json.dumps(info, indent=1))
