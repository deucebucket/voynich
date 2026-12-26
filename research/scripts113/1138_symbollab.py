"""Round 113 step 8: Symbol Lab set `voynich_drawn_objects` updated from the round-113 catalogue.

python3 scripts113/1138_symbollab.py
For every object and small object of data113/objects.json: data113/objects/lab/<id>.svg = the photo crop and the
unpainted crop (var/r113/layers/<page>/inkonly.jpg) side by side, each at most 140 px, JPEG embedded (< 64 KB).
data32/symbollab_sets.json: the round-56 items are kept unchanged (by-eye catalogue, their provenance), the round-113
items are added with their own provenance (machine segmentation, form type only, not verified by eye unless the S1
check saw them). Item ids: voynich_drawn_objects.<object id>.
"""
import base64
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib113 as L  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

LAB = L.DATA / "objects" / "lab"
SIDE = 140


def jpeg_b64(a):
    im = Image.fromarray(a)
    s = SIDE / max(im.size)
    if s < 1:
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=72)
    return base64.b64encode(b.getvalue()).decode(), im.size


def main():
    cat = json.loads((L.DATA / "objects.json").read_text())
    objs = [o for o in cat["objects"] if o["level"] in ("object", "small_object")]
    eye = {}
    kf = L.RES / "eye_s1_adjudicated.json"
    if kf.exists():
        eye = {r["id"]: r for r in json.loads(kf.read_text())["items"]}
    sets = json.loads((L.BASE / "data32/symbollab_sets.json").read_text())
    st = next(s for s in sets if s["set_id"] == "voynich_drawn_objects")
    old = [it for it in st["items"] if not it.get("round113")]
    tmpl = old[0]
    LAB.mkdir(parents=True, exist_ok=True)
    paths = dict(L.pages())
    cur, page_rgb, page_ink = None, None, None
    new = []
    for o in sorted(objs, key=lambda o: o["page"]):
        if o["page"] != cur:
            cur = o["page"]
            page_rgb = L.load_rgb(paths[cur])
            f = L.VAR / "layers" / cur / "inkonly.jpg"
            page_ink = np.asarray(Image.open(f).convert("RGB")) if f.exists() else None
        x0, y0, x1, y1 = o["bbox"]
        pad = int(0.06 * max(x1 - x0, y1 - y0)) + 8
        H, W = page_rgb.shape[:2]
        X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
        b1, (w1, h1) = jpeg_b64(page_rgb[Y0:Y1, X0:X1])
        parts = [f'<image x="0" y="0" width="{w1}" height="{h1}" href="data:image/jpeg;base64,{b1}"/>']
        wtot = w1
        if page_ink is not None:
            b2, (w2, h2) = jpeg_b64(page_ink[Y0:Y1, X0:X1])
            parts.append(f'<image x="{w1 + 6}" y="0" width="{w2}" height="{h2}" href="data:image/jpeg;base64,{b2}"/>')
            wtot = w1 + 6 + w2
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wtot} {h1}" width="{wtot}" height="{h1}">'
               + "".join(parts) + "</svg>")
        if len(svg) > 64 * 1024:
            continue
        (LAB / f"{o['id']}.svg").write_text(svg)
        e = eye.get(o["id"])
        verified = bool(e and e.get("outline") == "good")
        tags = [f"page: {o['page']}", f"section: {o['section']}", f"form type: {o['type']} ({o['type_conf']})", f"level: {o['level']}",
                "photo crop | unpainted crop", "round 113 (machine segmentation)"]
        if o["data56"]:
            tags.append("round 56 entries: " + ", ".join(o["data56"])[:180])
        it = dict(id=f"voynich_drawn_objects.{o['id']}", name=f"{o['page']} {o['type']} (form only)",
                  svg_path=f"../data113/objects/lab/{o['id']}.svg", meaning=None,
                  date=tmpl.get("date"), source=f"library/manuscripts/voynich/source/{paths[o['page']].name} box {o['bbox']} (page pixels)",
                  tags=tags,
                  citation=f"Yale, Beinecke MS 408 (Voynich MS), {o['page']}, box {o['bbox']} (round 113 object {o['id']})",
                  url=tmpl.get("url"), licence=tmpl.get("licence"),
                  produced="segmented by Segment Anything ViT-B prompted from the ink/paint map (round 113); left: photo crop, right: the round-113 unpainted page cropped the same way",
                  verified=verified,
                  verified_note=("outline checked by eye: good (round 113 S1 check)" if verified else
                                 "machine segmentation; outline and form type not checked by eye" if not e else
                                 f"outline checked by eye: {e.get('outline')} (round 113 S1 check)"),
                  round113=True)
        for k in ("date_start", "date_end", "date_basis", "date_confidence", "date_source", "pre1450"):
            if k in tmpl:
                it[k] = tmpl[k]
        new.append(it)
    st["items"] = old + new
    st["name"] = "Voynich drawn objects (round 56 by-eye catalogue + round 113 segmented catalogue)"
    st["description"] = (st["description"].split(" Round 113:")[0] + " Round 113: every drawn element segmented from the ink and paint "
                         "map (Segment Anything ViT-B), each shown as the photo crop beside its unpainted crop; form types only, no meanings. "
                         "The round-56 by-eye items are kept unchanged.")
    (L.BASE / "data32/symbollab_sets.json").write_text(json.dumps(sets, ensure_ascii=False, indent=1) + "\n")
    print(len(old), "round-56 items kept,", len(new), "round-113 items added")


if __name__ == "__main__":
    main()
