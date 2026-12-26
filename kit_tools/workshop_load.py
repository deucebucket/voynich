#!/usr/bin/env python3
"""Load this kit's research findings into a running Manuscript Workshop (optional; see docs/WORKSHOP.md).

Each graded ledger row (research/docs/ledger/grades.tsv) becomes one manuscript-level finding in the
workshop: title = round and row id, body = grade, null strength, rationale and the files of the round in
this kit, status mapped from the grade. Findings are written through the workshop's agent API
(`PUT /api/manuscripts/<slug>/findings/<key>`), so the workshop must run with `agent_api = true` and you
need an agent token (`ws agent ...`, see the workshop's docs/http-api.md and docs/security-model.md).

    python3 kit_tools/workshop_load.py --manuscript ms408 --token-file <file holding the token> --dry-run
    python3 kit_tools/workshop_load.py --manuscript ms408 --token-file <file holding the token>
    python3 kit_tools/workshop_load.py --manuscript ms408 --token-file <file> --fonts      # also the font pack

Only the loopback agent listener is accepted (default http://127.0.0.1:8461). Nothing is read from the
workshop except the replies to these writes; nothing is sent anywhere else. Re-running replaces the same
keys (`kit-R<row>`) with a new version, so it is safe to repeat. Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
GRADES = KIT / "research" / "docs" / "ledger" / "grades.tsv"
STATUS = {"Holds": "supported", "Partial Support": "mixed", "Not interpretable": "info"}
LOOPBACK = {"127.0.0.1", "localhost", "::1"}


def findings():
    with open(GRADES, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            key = row["round_key"].strip()
            card = KIT / "rounds" / f"R{key}" / "README.md"
            lines = [f"**Ledger grade:** {row['grade']}  ", f"**Null strength:** {row['null_strength']}", ""]
            if row.get("rationale"):
                lines += [row["rationale"].strip(), ""]
            if row.get("null_basis"):
                lines += ["**Null basis:** " + row["null_basis"].strip(), ""]
            lines.append(f"Source in the kit: `research/{row['source']}`" if row.get("source") else "")
            if card.exists():
                lines.append(f"Round card: `rounds/R{key}/README.md`")
            lines.append("No meaning is assigned to any word or glyph; results are numbers against controls.")
            body = "\n".join(lines)[:59_000]
            yield f"kit-{row['row_id']}", dict(
                title=f"Round {key} ({row['row_id']}): {row['grade']}"[:300],
                body=body,
                source=(f"research/{row['source']}" if row.get("source") else None),
                tags=["reproduction-kit", f"grade:{row['grade'].lower().replace(' ', '-')}"],
                status=STATUS.get(row["grade"], "info"),
                round=key[:64],
            )


FONT_DIR = KIT / "research" / "results95" / "font_v3" / "fonts"
FONTS = [("default", "Voynich Workshop v3 (traced, all hands)", "Voynich Workshop", None, "VoynichWorkshop/VoynichWorkshop.ttf")] + [
    (f"hand{i}", f"Voynich Workshop v3, scribe {i}", f"Voynich Workshop Hand {i}", str(i),
     f"VoynichWorkshop-Hand{i}/VoynichWorkshop-Hand{i}.ttf") for i in range(1, 6)]


def put_font(url, token, slug, variant, label, family, hand, path):
    q = {"variant": variant, "label": label, "family": family}
    if hand:
        q["hand"] = hand
    req = urllib.request.Request(f"{url.rstrip('/')}/api/manuscripts/{slug}/font?" + urllib.parse.urlencode(q),
                                 data=path.read_bytes(), method="PUT",
                                 headers={"Content-Type": "font/ttf", "Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status


def put(url, token, path, body):
    req = urllib.request.Request(url.rstrip("/") + path, data=json.dumps(body).encode(), method="PUT",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manuscript", required=True, help="the slug you gave the manuscript at import")
    ap.add_argument("--url", default="http://127.0.0.1:8461", help="the workshop's agent listener")
    ap.add_argument("--token-file", type=Path, help="file holding an agent token (required unless --dry-run)")
    ap.add_argument("--dry-run", action="store_true", help="print what would be written")
    ap.add_argument("--fonts", action="store_true", help="also upload the traced fonts as the manuscript's font pack")
    a = ap.parse_args()
    host = urllib.parse.urlparse(a.url).hostname
    if host not in LOOPBACK:
        sys.exit("refusing: the workshop listens on this computer only; use a loopback URL")
    items = list(findings())
    if a.dry_run:
        for k, f in items[:5]:
            print(k, json.dumps(f)[:200])
        print(f"{len(items)} findings would be written to manuscript '{a.manuscript}'")
        if a.fonts:
            for v, label, fam, hand, rel in FONTS:
                print(f"font variant {v}: {rel} ({(FONT_DIR / rel).stat().st_size} bytes)")
        return 0
    if not a.token_file:
        sys.exit("--token-file is required (create a token with the workshop's `ws agent` command)")
    token = a.token_file.read_text().strip()
    slug = urllib.parse.quote(a.manuscript, safe="")
    ok = 0
    for k, f in items:
        try:
            put(a.url, token, f"/api/manuscripts/{slug}/findings/{k}", f)
            ok += 1
        except urllib.error.HTTPError as e:
            print(f"{k}: HTTP {e.code} {e.read()[:200]!r}", file=sys.stderr)
            if e.code in (401, 403, 404):
                return 1
    print(f"{ok} of {len(items)} findings written to manuscript '{a.manuscript}'")
    if a.fonts:
        for v, label, fam, hand, rel in FONTS:
            try:
                put_font(a.url, token, slug, v, label, fam, hand, FONT_DIR / rel)
                print(f"font variant {v} uploaded")
            except urllib.error.HTTPError as e:
                print(f"font {v}: HTTP {e.code} {e.read()[:200]!r}", file=sys.stderr)
                ok = -1
    return 0 if ok == len(items) else 1


if __name__ == "__main__":
    sys.exit(main())
