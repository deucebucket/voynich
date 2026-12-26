#!/usr/bin/env python3
"""Round 65 shared code: ZL parsing for fRos, glyph units, the 3 x 3 grid, the T0 connector record.

The connector record (CONNECTORS) is the by-eye reading of the crops in results65/crops/
(made by 650_crops.py), one pass, written before any statistic (prereg T0)."""
import json, pathlib, re, sys
BASE = pathlib.Path(__file__).resolve().parent.parent
RES = BASE / "results65"; RES.mkdir(exist_ok=True)
ZL = BASE / "ledger/sources/voynich_nu_transliterations/ZL3b-n.txt"
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L10  # noqa: E402

GL = re.compile(r"cth|ckh|cph|cfh|ch|sh|qo|@\d+;|.")
def units(w): return GL.findall(w)
def near(a, b):
    """equal or one unit edit (lib10.one_edit) on unit tuples."""
    return a == b or L10.one_edit(a, b)

# ---------------------------------------------------------------- grid
CELL = {1: (0, 0), 2: (0, 1), 3: (0, 2), 4: (1, 0), 5: (1, 1), 6: (1, 2), 7: (2, 0), 8: (2, 1), 9: (2, 2)}
NODE = {v: k for k, v in CELL.items()}
NODES = list(range(1, 10))
def E(a, b): return (min(a, b), max(a, b))
PAIRS = [E(a, b) for a in NODES for b in NODES if a < b]
NEIGH = [p for p in PAIRS if max(abs(CELL[p[0]][0] - CELL[p[1]][0]), abs(CELL[p[0]][1] - CELL[p[1]][1])) == 1]
ORTH = [p for p in NEIGH if abs(CELL[p[0]][0] - CELL[p[1]][0]) + abs(CELL[p[0]][1] - CELL[p[1]][1]) == 1]
# approximate rosette centres on 0158 (fraction of width, height), as in 650_crops.py
CENTRE = {1: (0.236, 0.191), 4: (0.554, 0.167), 7: (0.821, 0.187),
          2: (0.236, 0.506), 5: (0.543, 0.506), 8: (0.821, 0.498),
          3: (0.243, 0.787), 6: (0.536, 0.794), 9: (0.821, 0.802)}

# ---------------------------------------------------------------- T0 record (by eye)
# ends: merges / open / tip / fades / unclear ; dir: node the narrow end / mouth points at, or None
CONNECTORS = [
    dict(id="C1", a=1, b=4, kind="band", ends=("merges", "merges"), dir=None, crop="gap_1-4_orth.jpg",
         note="broad double-banked causeway (hatched and wave-marked edges) from ring 1 to ring 4; inside it two trumpet/funnel shapes face each other joined by a short blue-banded tube (round-56 _11); a side band rises from it to the top margin fan (_01)"),
    dict(id="C2", a=4, b=7, kind="band", ends=("merges", "merges"), dir=None, crop="gap_4-7_orth.jpg",
         note="two banks (upper with blue scallops, lower wave-edged) from ring 4 to ring 7 across the fold; small stepped rectangular blocks drawn on both banks near the fold (_14); ring 7's castle sits where the band meets ring 7"),
    dict(id="C3", a=1, b=2, kind="pipe", ends=("merges", "merges"), dir=None, crop="gap_1-2_orth.jpg",
         note="left S-curved pipe, double edge lines, blue wave marks (_20)"),
    dict(id="C4", a=1, b=2, kind="pipe", ends=("merges", "tip"), dir=2, crop="gap_1-2_orth.jpg",
         note="right broad S-curved hatched pipe (_21), wide at ring 1, narrowing to a point on ring 2"),
    dict(id="C5", a=2, b=3, kind="band", ends=("merges", "merges"), dir=None, crop="gap_2-3_orth.jpg",
         note="four blue fan-shaped bands, two from ring 2 and two from ring 3, meeting at two knots either side of a small four-pointed diamond (_43, _48)"),
    dict(id="C6", a=7, b=8, kind="band", ends=("merges", "merges"), dir=None, crop="gap_7-8_orth.jpg",
         note="two banks from ring 7 down to ring 8 enclosing a scalloped field with three hanging spires"),
    dict(id="C7", a=8, b=9, kind="band", ends=("merges", "merges"), dir=None, crop="gap_8-9_orth.jpg",
         note="two scalloped blue-edged bands crossing in an hourglass between ring 8 and ring 9 (_55)"),
    dict(id="C8", a=4, b=5, kind="funnel", ends=("merges", "tip"), dir=5, crop="gap_4-5_orth.jpg",
         note="fan of dotted lines from rosette 4's central figure through its ring, narrowing to a point on the top of ring 5 (_13)"),
    dict(id="C9", a=5, b=6, kind="funnel", ends=("tip", "merges"), dir=5, crop="gap_5-6_orth.jpg",
         note="knotted collar on the bottom of ring 5 opening into a hatched triangular funnel (tent) that covers the top of rosette 6 (_52, _60); narrow end at 5"),
    dict(id="C10", a=3, b=6, kind="band", ends=("merges", "merges"), dir=None, crop="gap_3-6_orth.jpg",
         note="upper hatched band from ring 3 to ring 6 crossing the vertical fold"),
    dict(id="C11", a=3, b=6, kind="band", ends=("merges", "merges"), dir=None, crop="gap_3-6_orth.jpg",
         note="lower band with an 'MMM' zigzag row from ring 3 to ring 6, crossing C10 at the fold"),
    dict(id="C12", a=6, b=9, kind="band", ends=("merges", "merges"), dir=None, crop="gap_6-9_orth.jpg", uncertain=True,
         note="lower blue-scalloped band leaves ring 6 and reaches the damaged vertical fold; on the far side a band at the same height enters ring 9 low on its left (_66); continuity through the stained fold is inferred, not seen"),
]
# spurs: one end attached, the other free. 'toward' = the rosette nearest the free end; free_xy = crop pixel of the free end
SPURS = [
    dict(id="S1", a=6, toward=9, kind="band", free="fades", crop="gap_6-9_orth.jpg", free_px=(960, 950),
         note="upper band from ring 6, fish-tail end at the fold"),
    dict(id="S2", a=1, toward=5, kind="bundle", free="open", crop="gap_1-5_diag.jpg", free_px=(720, 620),
         note="bundle of five parallel tubes from ring 1 with round dark open ends, in the gap toward 5 (_18)"),
    dict(id="S3", a=7, toward=5, kind="pipe", free="open", crop="gap_7-8_orth.jpg", free_px=(400, 700),
         note="large scaled blue pipe from ring 7 ending at the vertical fold in a round dark open mouth with a tassel (_26)"),
    dict(id="S4", a=9, toward=5, kind="pipe", free="open", crop="gap_8-9_orth.jpg", free_px=(330, 850),
         note="scaled banded tube from ring 9 ending at the vertical fold in a round dark open mouth (_54)"),
    dict(id="S5", a=3, toward=5, kind="stalk", free="open", crop="gap_3-5_diag.jpg", free_px=(700, 850),
         note="curved stalk from ring 3 (and from the 2-3 knot) to a fringed blue-green tuft with a dark mouth at the vertical fold (_49, _50)"),
    dict(id="S6", a=2, toward=5, kind="rays", free="tip", crop="gap_2-5_orth.jpg", free_px=(850, 750), uncertain=True,
         note="hatched rays of rosette 2 converge to a small knot on its right rim at the crossing of the folds, facing ring 5; whether it touches ring 5 cannot be seen (fold crossing)"),
    dict(id="S7", a=8, toward=5, kind="rays", free="tip", crop="gap_5-8_orth.jpg", free_px=(1100, 880), uncertain=True,
         note="hatched rays of rosette 8 converge to its left rim at the crossing of the folds, facing ring 5; no drawn link across the fold"),
]
CORNERS = [
    dict(where="top-left corner", obj=["85v-and-86r-foldout_01", "85v-and-86r-foldout_02"], note="hatched hill/fan with blue ticks and a faint radiating disc, reached by a side band rising from C1"),
    dict(where="top-right corner", obj=["85v-and-86r-foldout_09"], note="small stepped hatched block with rule lines beyond ring 7's wing fans"),
    dict(where="bottom-left corner", obj=["85v-and-86r-foldout_69"], note="Brumbaugh's 'clock': small toothed circle with an L-shaped glyph, its own ZL text (fRos.112-115)"),
    dict(where="bottom-right corner", obj=["85v-and-86r-foldout_71"], note="faint wavy radiating strokes with a small centre"),
]
COUNTS = {  # ray / petal / compartment counts, by eye (prereg T0, descriptive)
    1: "centre an empty oval inside a pale crescent ring; two rings of blue-barred and scale cells, uncountable (dense)",
    2: "fan of scalloped petal lobes with hatched rays, about 7-9 lobes visible, partly lost in the fold; uncountable",
    3: "lobed outline holding wing, peanut and ribbon forms; centre an oval of cells with a five-lobed flower; no regular count",
    4: "about 16 blue rays (15-17) alternating with as many starred tan wedges; 9-10 round compartments in the ring, each with a fan of rays to the star (round 39: about 15 rays, about 10 lobes; round 56: eight compartments)",
    5: "two concentric scale rings; outer ring carries about 30 short tubes with dark open ends, in clusters; inner field with four vessels and figures; no petal count",
    6: "8 blue petals alternating with 8 starred tan wedges (round 39: 8); about 12 outer compartments, matching ZL's 12 labels 6:1-6:12",
    7: "star-filled disc with a text spiral; about 6 wing-like scalloped fans around the disc; castle on the left rim",
    8: "ring of tightly packed small circles (uncountable, over 60); hatched rays converge to the left rim",
    9: "five-armed blue star in a boxed frame; ladder-like ruled block; no regular ring count",
}
CASTLE = dict(
    obj="85v-and-86r-foldout_06", rosette=7, files=["results65/castle.png", "results65/castle_2x.png"],
    orientation="drawn radially on the left rim of rosette 7, top pointing outward (to the left); castle_2x is rotated 90 degrees so the top is up",
    walls="two crenellated wall lines one behind the other; front wall about 9 merlons (8-11), rear wall about 6-7 (5-8)",
    merlon_shape="swallowtail: each merlon drawn as two horns with a V notch (an 'M' outline) in both walls; no flat-topped merlon; confidence moderate (a quick pen zigzag can look like this)",
    towers="a tall tower with a conical pointed roof (left of centre), a smaller tower at the left end with a blue dot at its top, a tower at the right end with a pale (unpainted) cap",
    other="pairs of short vertical strokes in rows below each wall line (windows or loops); blue wash on the rear wall; a blue dot below the front wall; the castle sits where causeway C2 from rosette 4 meets ring 7",
    stepped_blocks="separately, small stepped rectangular blocks on both banks of C2 near the fold (results65/stepped_blocks.png): square steps, not swallowtail",
)

# ---------------------------------------------------------------- ZL parsing
def zl_lines():
    for l in open(ZL, encoding="utf-8", errors="replace"):
        m = re.match(r"<(f[^.>]+)\.(\d+),(.)(\w+)>\s+(.*)", l.rstrip("\n"))
        if m:
            pg, n, _, typ, txt = m.groups()
            yield pg, int(n), typ, txt

def clean_words(txt):
    t = re.sub(r"<!\d:\d+>", "", txt)
    t = t.replace("<->", ".")
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = t.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,]", t) if w and re.search(r"[a-z]", w)]

def ros_labels():
    """circle-tagged L loci of fRos -> list of (circle, locus number, [words])"""
    out = []
    for pg, n, typ, txt in zl_lines():
        if pg != "fRos" or not typ.startswith("L"): continue
        m = re.match(r"<!(\d):(\d+)>", txt)
        if m: out.append((int(m.group(1)), n, clean_words(txt)))
    return out

RING_CIRCLE = {2: 1, 20: 4, 35: 7, 47: 2, 62: 5, 87: 8, 94: 3, 122: 6, 133: 9}

def dump(obj, name):
    json.dump(obj, open(RES / name, "w"), indent=1)
