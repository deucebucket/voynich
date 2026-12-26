#!/usr/bin/env python3
"""Round 70r data step (no statistic): scribal manuscripts with their own line breaks, in reading order.

The scope review asked for a scribal line-broken manuscript control instead of prints.  The CATMuS copy used
in round 152 (var/r152/catmus_diplomatic_14_15c.jsonl) cannot serve: its rows are not in reading order
(hyphen-joined fragments across consecutive rows form attested words 41 of 423 times against 36 under
shuffling).  The HTR ground-truth sets below are ALTO files exported from eScriptorium, one file per page,
with TextBlocks and TextLines in reading order (unmarked word splits continue on the next line).

Sources (CC-BY 4.0; transcriptions only, no images; fetched by the library acquisition, data_library/texts/htr,
not in git):
  CREMMA Medii Aevi (cremma_medieval_lat): Latin, 12th-16th c.
  HTRomance Latin (htromance_latin): Latin, 9th-16th c.
  HTRomance Italian (htromance_italian): Italian, 14th-16th c.
Selection (fixed in PREREG70R before any statistic): prose manuscripts only, see PROSE / VERSE below.
Verse manuscripts are written to a separate, descriptive set (line-bounded natural text).

Line rules: TextBlocks tagged MainZone (or untagged); TextLines tagged DefaultLine (or untagged); heading,
interlinear, drop-capital and margin lines dropped.  A line-final hyphen mark (- = ¬ ⸗) is removed and both
fragments stay words (as round 51's real_text).  Words are maximal runs of letters, combining marks, the
Tironian et and private-use MUFI characters; everything else (punctus, spaces) separates words.  Lower case.
Units: NFD characters with every combining mark attached to the preceding base character (round 152 "atomic").
Page = one ALTO file; paragraph = one TextBlock.

    python3 rounds_rerun/R70r/scripts/70r0_build_scribal.py --root <path to data_library/texts/htr>
writes rounds_rerun/R70r/data/scribal_lines.json.gz  ({set: [{ms, page, block, lines: [[word, ...], ...]}]})
"""
import argparse
import gzip
import io
import json
import pathlib
import re
import tarfile
import unicodedata
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "data" / "scribal_lines.json.gz"

# CREMMA folders (data-registry.csv): prose vs verse/liturgical by content
CREMMA_PROSE = ["Egerton821", "H318", "CLM13027", "Latin16195", "WettF0015", "Arras-861", "BIS-193", "Phi_10a135",
                "Mazarine915", "UBL758", "PalLat373", "LaurentianusPluteus53.08", "LaurentianusPluteus53.09",
                "CCCC-MSS-165"]
CREMMA_VERSE = ["CCCC-MSS-236", "LaurentianusPluteus33.31", "LaurentianusPluteus39.34", "Latin6395", "Latin8236"]
CREMMA_SKIP = ["SBB_PK_Hdschr25", "BGO-511"]          # book of hours, psalm: liturgical, neither set
# HTRomance Latin (README genre column): Poetry is verse, everything else prose
HTRL_VERSE = ["bnf-lat-8001", "bnf-lat-17903", "bnf-lat-14137", "bnf-smith-lesouëf-11", "bnf-arsenal-ms-1046",
              "bnf-nal-1909"]
# HTRomance Italian (README type column)
HTRI_PROSE = ["bnf-it-481", "bnf-it-590", "bnf-it-434", "bnf-it-783", "bnf-it-820"]
HTRI_VERSE = ["bnf-it-79", "bnf-it-594", "bnf-it-70", "bnf-it-583", "bnf-it-1534"]
HTRI_SKIP = ["bnf-it-912"]                             # price catalogue (lists)

HYPHENS = "-=¬⸗"
TIRONIAN = "⁊"


def _ok(ch):
    if ch == TIRONIAN or "" <= ch <= "":
        return True
    return unicodedata.category(ch)[0] in "LM"


def words_of(text):
    t = text.rstrip()
    while t and t[-1] in HYPHENS:
        t = t[:-1]
    out, cur = [], ""
    for ch in unicodedata.normalize("NFD", t.lower()):
        if _ok(ch):
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ""
    if cur:
        out.append(cur)
    return [w for w in out if any(unicodedata.category(c)[0] != "M" for c in w)]


def units_of(word):
    units = []
    for ch in word:
        if unicodedata.category(ch)[0] == "M" and units:
            units[-1] += ch
        else:
            units.append(ch)
    return units


def parse_alto(data):
    root = ET.fromstring(data)
    ns = root.tag[:root.tag.index("}") + 1] if root.tag.startswith("{") else ""
    labels = {e.get("ID"): e.get("LABEL") for e in root.iter(ns + "OtherTag")}
    blocks = []
    for b in root.iter(ns + "TextBlock"):
        bl = labels.get((b.get("TAGREFS") or "").split(" ")[0])
        if bl not in (None, "MainZone"):
            continue
        lines = []
        for ln in b.iter(ns + "TextLine"):
            ll = labels.get((ln.get("TAGREFS") or "").split(" ")[0])
            if ll not in (None, "DefaultLine"):
                continue
            text = " ".join(s.get("CONTENT", "") for s in ln.iter(ns + "String"))
            ws = words_of(text)
            if ws:
                lines.append(ws)
        if lines:
            blocks.append(lines)
    return blocks


def pages_from_dir(d):
    files = sorted(p for p in d.glob("*.xml") if not p.name.endswith(".chocomufin.xml"))
    for p in files:
        choco = p.with_name(p.name[:-4] + ".chocomufin.xml")
        yield p.stem, (choco if choco.exists() else p).read_bytes()


def pages_from_tar(tf, folder):
    names = sorted(n for n in tf.getnames() if n.startswith(f"data/{folder}/") and n.endswith(".xml")
                   and not n.endswith(".chocomufin.xml"))
    have = set(tf.getnames())
    for n in names:
        c = n[:-4] + ".chocomufin.xml"
        yield pathlib.PurePath(n).stem, tf.extractfile(c if c in have else n).read()


def collect(source_name, ms, pages):
    recs = []
    for page, data in pages:
        for k, lines in enumerate(parse_alto(data)):
            recs.append({"source": source_name, "ms": ms, "page": f"{ms}/{page}", "block": k,
                         "lines": [[ "".join(units_of(w)) for w in ln] for ln in lines]})
    return recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="data_library/texts/htr folder")
    a = ap.parse_args()
    root = pathlib.Path(a.root)
    sets = {"latin_prose": [], "italian_prose": [], "latin_verse": [], "italian_verse": []}
    tf = tarfile.open(root / "cremma_medieval_lat" / "cremma_medieval_lat_transcriptions.tar.xz")
    for ms in CREMMA_PROSE + CREMMA_VERSE:
        sets["latin_prose" if ms in CREMMA_PROSE else "latin_verse"] += collect("cremma_medieval_lat", ms,
                                                                               pages_from_tar(tf, ms))
    tf = tarfile.open(root / "htromance_latin" / "htromance_latin_transcriptions.tar.xz")
    folders = sorted({n.split("/")[1] for n in tf.getnames() if n.startswith("data/") and n.count("/") >= 2})
    for ms in folders:
        sets["latin_verse" if ms in HTRL_VERSE else "latin_prose"] += collect("htromance_latin", ms,
                                                                             pages_from_tar(tf, ms))
    for ms in HTRI_PROSE + HTRI_VERSE:
        sets["italian_prose" if ms in HTRI_PROSE else "italian_verse"] += collect(
            "htromance_italian", ms, pages_from_dir(root / "htromance_italian" / "data" / ms))
    meta = {k: {"blocks": len(v), "pages": len({r["page"] for r in v}), "mss": len({r["ms"] for r in v}),
                "lines": sum(len(r["lines"]) for r in v), "words": sum(len(l) for r in v for l in r["lines"])}
            for k, v in sets.items()}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    buf = json.dumps({"meta": meta, "sets": sets}, ensure_ascii=False, separators=(",", ":")).encode()
    with gzip.GzipFile(OUT, "wb", mtime=0) as f:
        f.write(buf)
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
