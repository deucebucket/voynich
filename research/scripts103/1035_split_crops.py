#!/usr/bin/env python3
"""Round 103: tall-context crops of every split gallows (round-35 boxes), one image per locus,
from the left half to the right half, high enough to hold the crossbar.  Writes
results103/split/<locus>.png and results103/split/index.json.  No statistic here."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common103 as c
from PIL import Image

SRC = c.BASE / "library" / "manuscripts" / "voynich" / "source"
OUT = c.RES / "split"
OUT.mkdir(exist_ok=True)
CODES = ("@132", "@216", "@133", "@196")
ONE_SIDED = ("f42r.1", "f68r1.30", "f68r2.7", "fRos.33", "f90v2.1", "f100r.12", "f101r.3")


def main():
    loc = json.loads((c.BASE / "results35" / "locations.json").read_text())
    occ = json.loads((c.BASE / "results35" / "occurrences.json").read_text())["occurrences"]
    by = {}
    for o in occ:
        if o["code"] in CODES or o["locus"] in ONE_SIDED:
            by.setdefault(o["locus"], []).append(dict(o, **{"loc": loc.get(o["id"], {})}))
    index = []
    for locus, os_ in sorted(by.items()):
        boxes = [x["loc"]["box"] for x in os_ if x["loc"].get("box") and x["loc"]["box"][2] > 0]
        rec = dict(locus=locus, codes=[x["code"] for x in os_], zl_line=os_[0]["zl_line"],
                   para_first=os_[0]["para_first"], conf=[x["loc"].get("conf") for x in os_],
                   one_sided_listed=locus in ONE_SIDED, img=None)
        if boxes:
            img = os_[0]["loc"]["img"]
            x0 = min(b[0] for b in boxes); x1 = max(b[2] for b in boxes)
            y0 = min(b[1] for b in boxes); y1 = max(b[3] for b in boxes)
            h = max(45, min(b[3] - b[1] for b in boxes))
            im = Image.open(SRC / img)
            box = (max(0, x0 - 90), max(0, y0 - int(3.2 * h)), min(im.width, x1 + 110), min(im.height, y1 + int(0.5 * h)))
            cr = im.crop(box)
            s = 800 / max(cr.width, cr.height)
            cr = cr.resize((int(cr.width * s), int(cr.height * s)), Image.LANCZOS)
            name = locus.replace(".", "_") + ".png"
            cr.save(OUT / name)
            rec.update(img=name, page_image=img, crop_box=list(box), boxes=boxes)
        index.append(rec)
    (OUT / "index.json").write_text(json.dumps(index, indent=1))
    for r in index:
        print(r["locus"], r["codes"], r["img"], r["zl_line"][:70])


if __name__ == "__main__":
    main()
