"""Round 64 shared definitions: panels, images, wheel centres, sign properties."""
import json, math
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SRC = BASE / "library/manuscripts/voynich/source"
D56 = BASE / "data56/objects/index.json"
ZL = BASE / "ledger/sources/voynich_nu_transliterations/ZL3b-n.txt"
OUT = BASE / "results64"
DAT = BASE / "data64"

# panel -> (sign, image page label in data56, image file, wheel centre key in results39/wheels.json or explicit centre)
# round 39 named the 0127 wheel f70v1 and the 0128 wheel f70v2; image content shows Pisces on 0127.
PANELS = [
    ("f70v2", "Pisces", "70v-part", "0127-70v-part.jpg", "f70v1"),
    ("f70v1", "Aries", "70v-part-2", "0128-70v-part-2.jpg", "f70v2"),
    ("f71r", "Aries", "f71r", "0129-f71r.jpg", "f71r"),
    ("f71v", "Taurus", "71v-and-72r", "0130-71v-and-72r.jpg", "f71v"),
    ("f72r1", "Taurus", "71v-and-72r", "0130-71v-and-72r.jpg", "f72r1"),
    ("f72r2", "Gemini", "71v-and-72r", "0130-71v-and-72r.jpg", "f72r2"),
    ("f72r3", "Cancer", "71v-and-72r", "0130-71v-and-72r.jpg", "f72r3"),
    ("f72v3", "Leo", "72v-part", "0131-72v-part.jpg", "f72v1"),
    ("f72v2", "Virgo", "72v-part", "0131-72v-part.jpg", "f72v2"),
    ("f72v1", "Libra", "72v-part-2", "0132-72v-part-2.jpg", "f72v3"),
    ("f73r", "Scorpio", "f73r", "0133-f73r.jpg", "f73r"),
    ("f73v", "Sagittarius", "f73v", "0134-f73v.jpg", "f73v"),
]
PANEL = {p[0]: dict(sign=p[1], page56=p[2], image=p[3], w39=p[4]) for p in PANELS}
SIGNS = ["Pisces", "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius"]  # book order

# Ptolemy Tetrabiblos I.12, I.17, I.18; Alcabitius Introductorius Differentia I
ELEMENT = dict(Aries="fire", Leo="fire", Sagittarius="fire", Taurus="earth", Virgo="earth",
               Gemini="air", Libra="air", Cancer="water", Scorpio="water", Pisces="water")
MASC = {s: s in ("Aries", "Gemini", "Leo", "Libra", "Sagittarius") for s in SIGNS}
SOLAR = {s: s in ("Leo", "Virgo", "Libra", "Scorpio", "Sagittarius") for s in SIGNS}


def centres():
    w = json.load(open(BASE / "results39/wheels.json"))
    out = {}
    for p, d in PANEL.items():
        out[p] = list(w[d["w39"]]["centre_full"])
    ov = DAT / "centre_overrides.json"
    if ov.exists():
        out.update(json.load(open(ov)))
    return out


def polar(cx, cy, x, y):
    """angle clockwise from 12 o'clock (deg), radius px"""
    dx, dy = x - cx, y - cy
    return (math.degrees(math.atan2(dx, -dy)) % 360.0), math.hypot(dx, dy)
