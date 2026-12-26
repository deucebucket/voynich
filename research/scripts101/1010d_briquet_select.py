#!/usr/bin/env python3
"""Round 101: select Briquet (1907) watermarks whose dated attestations all fall in 1350-1450.

Input: entries from 1010b. Usage: python3 -I 1010d_briquet_select.py <entries.json> <out_eligible.json>
Eligibility (all must hold):
  - at least one year in the entry's main attestation (the dated document Briquet cites first);
  - every year of the main attestation and of the "Var. ident." list lies in 1350..1450
    ("Var. simil." and "Voy." literature references are not used for dating);
  - the next entry number was also parsed (so the entry text is closed off correctly), text < 600 chars,
    and no OCR-damaged year token such as "14(5" occurs in the text.
Output: all eligible entries of the motif classes in CLASSES (running-head motif, OCR-normalised).  The final
pick (PER_CLASS per class, spread evenly over the class's number order) is made in 1010f after the second OCR
(1010e) and the plate cut, so that only entries whose dates both OCRs agree on and whose plate cut succeeded
are used."""
import sys, re, json
import numpy as np

CLASSES = ["Agneau pascal", "Ancre", "Arc", "Balance", "Basilic", "Bouc", "Cercle", "Cerf", "Chapeau", "Cheval",
           "Chien", "Ciseaux", "Clef", "Cloche", "Couronne", "Coutelas", "Croissant", "Croix grecque", "Croix latine",
           "Dauphin", "Demi-licorne", "Etoile", "Feuille", "Fleur", "Fleur de lis", "Fruit", "Griffon", "Hache",
           "Huchet", "Licorne", "Lion", "Main", "Monts, Montagnes ou Collines", "Oiseau", "Raisin", "Roue dentée",
           "Serpent", "Tête de Bœuf", "Tête de Cheval", "Tête humaine", "Lettre P", "Lettre R"]


def norm_motif(m):
    if not m:
        return None
    m = re.sub(r"[»*,.%^\s-]+$", "", m.strip())
    if re.match(r"^T[èée]te humaine", m):
        return "Tête humaine"
    m = re.sub(r"^T[èée]te (d[oe]|île) ", "Tête de ", m)
    m = m.replace("Huehet", "Huchet").replace("Cœui", "Cœur")
    m = re.sub(r"^Fleur (île|do|de) lis$", "Fleur de lis", m)
    m = re.sub(r"^Licorne simple$", "Licorne", m)
    return m


BAD_YEAR = re.compile(r"\b1[2-6]\d?[(\[{)!?lIoO][\d]")

E = json.loads(open(sys.argv[1]).read())
nos = {e["no"] for e in E}
elig = {}
for e in E:
    y = e["years"]["main"] + e["years"]["ident"]
    if not e["years"]["main"] or e["no"] + 1 not in nos or len(e["text"]) >= 600 or BAD_YEAR.search(e["text"]):
        continue
    if min(y) < 1350 or max(y) > 1450:
        continue
    m = norm_motif(e["motif"])
    if m in CLASSES:
        e["motif_norm"] = m
        e["date_start"], e["date_end"] = min(y), max(y)
        elig.setdefault(m, []).append(e)
out = []
for c in CLASSES:
    L = sorted(elig.get(c, []), key=lambda e: e["no"])
    print(f"{c:32s} eligible {len(L):4d}")
    out += L
open(sys.argv[2], "w").write(json.dumps(out, ensure_ascii=False, indent=0))
print("eligible total", len(out))
